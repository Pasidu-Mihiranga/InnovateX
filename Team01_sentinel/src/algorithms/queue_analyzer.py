# @algorithm Queue Length Analysis | Analyze and detect long queue situations

from typing import Dict, Any, List, Optional
from src.utils.logger import setup_logger
from src.config.settings import LONG_QUEUE_THRESHOLD

logger = setup_logger(__name__)

class QueueAnalyzer:
    """Analyze queue lengths and detect issues"""
    
    def __init__(self, threshold: int = LONG_QUEUE_THRESHOLD):
        self.threshold = threshold
    
    def detect_long_queue(self, queue_event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect long queue length
        
        Logic:
        - Check if customer count exceeds threshold
        - Generate alert for long queue
        """
        
        customer_count = queue_event['customer_count']
        station_id = queue_event['station_id']
        
        if customer_count >= self.threshold:
            return {
                'event_name': 'Long Queue Length',
                'station_id': station_id,
                'num_of_customers': customer_count,
                'timestamp': queue_event['timestamp']
            }
        
        return None
    
    def analyze_queue_trends(self, queue_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze queue trends over time"""
        if not queue_events:
            return {}
        
        customer_counts = [e['customer_count'] for e in queue_events]
        dwell_times = [e['average_dwell_time'] for e in queue_events]
        
        return {
            'avg_customers': sum(customer_counts) / len(customer_counts),
            'max_customers': max(customer_counts),
            'avg_dwell_time': sum(dwell_times) / len(dwell_times),
            'max_dwell_time': max(dwell_times),
            'trend': 'increasing' if customer_counts[-1] > customer_counts[0] else 'decreasing'
        }
    
    def get_total_customers_waiting(self, queue_events: List[Dict[str, Any]]) -> int:
        """Get total customers waiting across all stations"""
        if not queue_events:
            return 0
        
        # Get latest event per station
        station_latest = {}
        for event in queue_events:
            station_id = event['station_id']
            if station_id not in station_latest or event['timestamp'] > station_latest[station_id]['timestamp']:
                station_latest[station_id] = event
        
        total = sum(e['customer_count'] for e in station_latest.values())
        return total