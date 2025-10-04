# @algorithm Barcode Switching Detection | Detect price/weight mismatch indicating barcode fraud

from typing import Dict, Any, List, Optional
import pandas as pd
from datetime import datetime, timedelta
from src.utils.logger import setup_logger
from src.config.settings import PRICE_VARIANCE_THRESHOLD, WEIGHT_VARIANCE_THRESHOLD, EVENT_COOLDOWN_SECONDS

logger = setup_logger(__name__)

class BarcodeSwitchingDetector:
    """Detect barcode switching fraud with deduplication"""
    
    def __init__(self, products_df: pd.DataFrame):
        self.products_df = products_df
        self.price_threshold = PRICE_VARIANCE_THRESHOLD
        self.weight_threshold = WEIGHT_VARIANCE_THRESHOLD
        self.last_events: Dict[str, datetime] = {}  # key: SKU_station_customer
    
    def detect(self, pos_event: Dict[str, Any], 
               recognition_event: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        
        scanned_sku = pos_event['sku']
        scanned_barcode = str(pos_event['barcode'])
        station_id = pos_event['station_id']
        customer_id = pos_event['customer_id']
        timestamp = pd.Timestamp(pos_event['timestamp'])
        
        key = f"{scanned_sku}_{station_id}_{customer_id}"
        
        # Deduplication: skip if event recently fired
        if key in self.last_events:
            if (timestamp - self.last_events[key]).total_seconds() < EVENT_COOLDOWN_SECONDS:
                return None
        
        # Get expected product
        expected_product = self.products_df[self.products_df['SKU'] == scanned_sku]
        if expected_product.empty:
            logger.warning(f"Product {scanned_sku} not found in catalog")
            return None
        
        expected_price = float(expected_product.iloc[0]['price'])
        expected_weight = float(expected_product.iloc[0]['weight'])
        
        actual_price = pos_event['price']
        actual_weight = pos_event['weight_g']
        
        price_diff = abs(expected_price - actual_price) / expected_price if expected_price > 0 else 0
        weight_diff = abs(expected_weight - actual_weight) / expected_weight if expected_weight > 0 else 0
        
        actual_sku = None
        if recognition_event:
            predicted_sku = recognition_event['predicted_product']
            if predicted_sku != scanned_sku and recognition_event['accuracy'] > 0.7:
                actual_sku = predicted_sku
        
        if (price_diff > self.price_threshold or weight_diff > self.weight_threshold) or actual_sku:
            self.last_events[key] = timestamp
            return {
                'event_name': 'Barcode Switching',
                'station_id': station_id,
                'customer_id': customer_id,
                'actual_sku': actual_sku or scanned_sku,
                'scanned_sku': scanned_sku,
                'timestamp': str(timestamp)
            }
        return None
    
    def detect_from_correlation(self, pos_event: Dict[str, Any], 
                               recognition_events: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        if recognition_events:
            recognition_events.sort(
                key=lambda e: abs((pd.Timestamp(e['timestamp']) - pd.Timestamp(pos_event['timestamp'])).total_seconds())
            )
            closest_recognition = recognition_events[0]
        else:
            closest_recognition = None
        
        return self.detect(pos_event, closest_recognition)
