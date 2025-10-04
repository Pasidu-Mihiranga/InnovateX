from typing import Dict, Any, List
from datetime import datetime
from src.utils.logger import setup_logger
from src.utils.helpers import parse_timestamp, calculate_percentage_diff

logger = setup_logger(__name__)

class FeatureExtractor:
    """Extract features from raw events for detection algorithms"""
    
    @staticmethod
    def extract_transaction_features(pos_event: Dict[str, Any]) -> Dict[str, Any]:
        """Extract features from POS transaction"""
        return {
            'timestamp': pos_event['timestamp'],
            'station_id': pos_event['station_id'],
            'customer_id': pos_event['customer_id'],
            'sku': pos_event['sku'],
            'price': pos_event['price'],
            'weight': pos_event['weight_g'],
            'barcode': pos_event['barcode']
        }
    
    @staticmethod
    def extract_queue_features(queue_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract aggregate queue features"""
        if not queue_events:
            return {}
        
        latest = queue_events[-1]
        customer_counts = [e['customer_count'] for e in queue_events]
        dwell_times = [e['average_dwell_time'] for e in queue_events]
        
        return {
            'current_customer_count': latest['customer_count'],
            'current_dwell_time': latest['average_dwell_time'],
            'avg_customer_count': sum(customer_counts) / len(customer_counts),
            'max_customer_count': max(customer_counts),
            'avg_dwell_time': sum(dwell_times) / len(dwell_times),
            'max_dwell_time': max(dwell_times),
            'station_id': latest['station_id']
        }
    
    @staticmethod
    def calculate_weight_difference(expected_weight: float, actual_weight: float) -> Dict[str, float]:
        """Calculate weight difference metrics"""
        absolute_diff = abs(expected_weight - actual_weight)
        percentage_diff = calculate_percentage_diff(expected_weight, actual_weight)
        
        return {
            'absolute_difference': absolute_diff,
            'percentage_difference': percentage_diff,
            'within_tolerance': absolute_diff <= 50  # 50g tolerance
        }
    
    @staticmethod
    def calculate_price_difference(expected_price: float, actual_price: float) -> Dict[str, float]:
        """Calculate price difference metrics"""
        absolute_diff = abs(expected_price - actual_price)
        percentage_diff = calculate_percentage_diff(expected_price, actual_price)
        
        return {
            'absolute_difference': absolute_diff,
            'percentage_difference': percentage_diff,
            'suspicious': percentage_diff > 0.3  # 30% threshold
        }
    
    @staticmethod
    def extract_time_based_features(events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract time-based features from event sequence"""
        if not events:
            return {}
        
        timestamps = [parse_timestamp(e['timestamp']) for e in events]
        timestamps.sort()
        
        # Calculate time gaps
        time_gaps = []
        for i in range(1, len(timestamps)):
            gap = (timestamps[i] - timestamps[i-1]).total_seconds()
            time_gaps.append(gap)
        
        return {
            'event_count': len(events),
            'time_span': (timestamps[-1] - timestamps[0]).total_seconds() if len(timestamps) > 1 else 0,
            'avg_time_gap': sum(time_gaps) / len(time_gaps) if time_gaps else 0,
            'max_time_gap': max(time_gaps) if time_gaps else 0,
            'min_time_gap': min(time_gaps) if time_gaps else 0
        }
    
    @staticmethod
    def extract_rfid_coverage(rfid_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract RFID coverage statistics"""
        if not rfid_events:
            return {'total_reads': 0, 'unique_skus': 0, 'in_scan_area': 0}
        
        unique_skus = set(e['sku'] for e in rfid_events)
        in_scan_area = sum(1 for e in rfid_events if e['location'] == 'IN_SCAN_AREA')
        
        return {
            'total_reads': len(rfid_events),
            'unique_skus': len(unique_skus),
            'in_scan_area': in_scan_area,
            'out_scan_area': len(rfid_events) - in_scan_area
        }