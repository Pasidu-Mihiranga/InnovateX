# @algorithm System Crash Detection | Detect and track system failures and crashes

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from src.utils.logger import setup_logger
from src.utils.helpers import parse_timestamp
from src.config.settings import SYSTEM_CRASH_DETECTION_WINDOW

logger = setup_logger(__name__)

class SystemCrashDetector:
    """Detect system crashes and errors"""
    
    def __init__(self):
        self.crash_tracking = {}  # station_id: crash_start_time
    
    def detect(self, pos_events: List[Dict[str, Any]], 
               station_id: str) -> Optional[Dict[str, Any]]:
        """
        Detect system crashes
        
        Logic:
        - Monitor status field for "System Crash"
        - Track crash duration
        - Generate event when crash detected
        """
        
        crash_events = [
            e for e in pos_events 
            if e.get('status') == 'System Crash' and e['station_id'] == station_id
        ]
        
        if not crash_events:
            # Check if previously crashed and now recovered
            if station_id in self.crash_tracking:
                del self.crash_tracking[station_id]
            return None
        
        # Get earliest crash event
        earliest_crash = min(crash_events, key=lambda x: x['timestamp'])
        crash_time = parse_timestamp(earliest_crash['timestamp'])
        
        # Check if this is a new crash
        if station_id not in self.crash_tracking:
            self.crash_tracking[station_id] = crash_time
            
            return {
                'event_name': 'Unexpected Systems Crash',
                'station_id': station_id,
                'timestamp': earliest_crash['timestamp'],
                'duration_seconds': 0  # Will be updated when crash ends
            }
        
        return None
    
    def get_crash_duration(self, station_id: str) -> Optional[int]:
        """Get current crash duration for a station"""
        if station_id in self.crash_tracking:
            duration = (datetime.now() - self.crash_tracking[station_id]).total_seconds()
            return int(duration)
        return None