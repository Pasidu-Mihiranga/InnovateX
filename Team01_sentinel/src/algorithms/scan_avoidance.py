# @algorithm Scan Avoidance Detection | Detect items in RFID scan area not scanned at POS

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from src.utils.logger import setup_logger
from src.utils.helpers import parse_timestamp
from src.config.settings import SCAN_AVOIDANCE_TIME_WINDOW, RFID_POS_MISMATCH_THRESHOLD

logger = setup_logger(__name__)

class ScanAvoidanceDetector:
    """Detect scan avoidance incidents"""
    
    def __init__(self, time_window: int = SCAN_AVOIDANCE_TIME_WINDOW):
        self.time_window = time_window
    
    def detect(self, rfid_events: List[Dict], pos_events: List[Dict], 
               station_id: str) -> Optional[Dict[str, Any]]:
        """
        Detect scan avoidance by comparing RFID reads with POS scans
        
        Logic:
        - Get all RFID items in scan area within time window
        - Get all POS scanned items in same window
        - If RFID detected items not in POS, flag as scan avoidance
        """
        
        if not rfid_events:
            return None
        
        # Filter RFID events in scan area for this station
        rfid_in_scan = [
            e for e in rfid_events 
            if e['location'] == 'IN_SCAN_AREA' and e['station_id'] == station_id
        ]
        
        if not rfid_in_scan:
            return None
        
        # Get unique SKUs detected by RFID
        rfid_skus = set(e['sku'] for e in rfid_in_scan)
        
        # Get unique SKUs scanned at POS
        pos_skus = set(e['sku'] for e in pos_events if e['station_id'] == station_id)
        
        # Find items detected by RFID but not scanned
        unscanned_skus = rfid_skus - pos_skus
        
        if len(unscanned_skus) > RFID_POS_MISMATCH_THRESHOLD:
            # Find the latest event time for this detection
            latest_rfid = max(rfid_in_scan, key=lambda x: x['timestamp'])
            
            # Get customer ID from most recent POS transaction if available
            customer_id = None
            if pos_events:
                recent_pos = max(pos_events, key=lambda x: x['timestamp'])
                customer_id = recent_pos.get('customer_id')
            
            # Pick one SKU for the event (typically the first unscanned)
            product_sku = list(unscanned_skus)[0]
            
            return {
                'event_name': 'Scanner Avoidance',
                'station_id': station_id,
                'customer_id': customer_id,
                'product_sku': product_sku,
                'timestamp': latest_rfid['timestamp'],
                'unscanned_count': len(unscanned_skus)
            }
        
        return None
    
    def detect_from_buffer(self, data_buffer, station_id: str) -> Optional[Dict[str, Any]]:
        """Detect using data buffer"""
        rfid_events = data_buffer.get_recent_events(station_id, 'rfid', self.time_window)
        pos_events = data_buffer.get_recent_events(station_id, 'pos', self.time_window)
        
        return self.detect(rfid_events, pos_events, station_id)