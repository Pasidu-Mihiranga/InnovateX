# @algorithm Wait Time Analysis | Detect excessive customer wait times

from typing import Dict, Any, Optional, List
from src.utils.logger import setup_logger
from src.config.settings import LONG_WAIT_TIME_THRESHOLD

logger = setup_logger(__name__)

class WaitTimeAnalyzer:
    """Analyze customer wait times"""
    
    def __init__(self, threshold: int = LONG_WAIT_TIME_THRESHOLD):
        self.threshold = threshold

    def detect_long_wait_time(self, queue_event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect long wait times
        
        Logic:
        - Check if average dwell time exceeds threshold
        - Generate alert for excessive wait
        """
        
        dwell_time = queue_event['average_dwell_time']
        station_id = queue_event['station_id']
        
        if dwell_time >= self.threshold:
            # Try to get customer_id from context if available
            customer_id = queue_event.get('customer_id', 'Unknown')
            
            return {
                'event_name': 'Long Wait Time',
                'station_id': station_id,
                'customer_id': customer_id,
                'wait_time_seconds': int(dwell_time),
                'timestamp': queue_event['timestamp']
            }
        
        return None
    
    def calculate_average_wait_time(self, queue_events: List[Dict[str, Any]]) -> float:
        """Calculate average wait time across events"""
        if not queue_events:
            return 0.0
        
        dwell_times = [e['average_dwell_time'] for e in queue_events]
        return sum(dwell_times) / len(dwell_times)
