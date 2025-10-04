# @algorithm Weight Discrepancy Detection | Detect weight mismatches at checkout scale

from typing import Dict, Any, Optional
import pandas as pd
from datetime import datetime, timedelta
from src.utils.logger import setup_logger
from src.config.settings import WEIGHT_TOLERANCE_GRAMS, WEIGHT_MISMATCH_PERCENTAGE, EVENT_COOLDOWN_SECONDS

logger = setup_logger(__name__)

class WeightDiscrepancyDetector:
    """Detect weight discrepancies with deduplication"""
    
    def __init__(self, products_df: pd.DataFrame):
        self.products_df = products_df
        self.tolerance_grams = WEIGHT_TOLERANCE_GRAMS
        self.tolerance_percentage = WEIGHT_MISMATCH_PERCENTAGE
        self.last_events: Dict[str, datetime] = {}
    
    def detect(self, pos_event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        sku = pos_event['sku']
        actual_weight = pos_event['weight_g']
        station_id = pos_event['station_id']
        customer_id = pos_event['customer_id']
        timestamp = pd.Timestamp(pos_event['timestamp'])
        
        key = f"{sku}_{station_id}_{customer_id}"
        
        if key in self.last_events and (timestamp - self.last_events[key]).total_seconds() < EVENT_COOLDOWN_SECONDS:
            return None
        
        product = self.products_df[self.products_df['SKU'] == sku]
        if product.empty:
            logger.warning(f"Product {sku} not found in catalog")
            return None
        
        expected_weight = float(product.iloc[0]['weight'])
        absolute_diff = abs(expected_weight - actual_weight)
        percentage_diff = absolute_diff / expected_weight if expected_weight > 0 else 0
        
        if absolute_diff > self.tolerance_grams and percentage_diff > self.tolerance_percentage:
            self.last_events[key] = timestamp
            return {
                'event_name': 'Weight Discrepancies',
                'station_id': station_id,
                'customer_id': customer_id,
                'product_sku': sku,
                'expected_weight': int(expected_weight),
                'actual_weight': int(actual_weight),
                'timestamp': str(timestamp)
            }
        
        return None
