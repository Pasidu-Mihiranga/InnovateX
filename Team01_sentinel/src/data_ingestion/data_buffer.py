from collections import defaultdict, deque
from typing import Dict, Any, List
from datetime import datetime, timedelta
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class DataBuffer:
    """Buffer to store recent events for correlation and analysis"""
    
    def __init__(self, window_seconds: int = 60):
        self.window_seconds = window_seconds
        
        # Separate buffers for each data type
        self.rfid_buffer = deque(maxlen=1000)
        self.pos_buffer = deque(maxlen=1000)
        self.queue_buffer = deque(maxlen=1000)
        self.product_recognition_buffer = deque(maxlen=1000)
        self.inventory_buffer = {}  # Latest inventory snapshot
        
        # Station-wise buffers
        self.station_buffers = defaultdict(lambda: {
            'rfid': deque(maxlen=100),
            'pos': deque(maxlen=100),
            'queue': deque(maxlen=100),
            'recognition': deque(maxlen=100)
        })
    
    def add_rfid_event(self, event: Dict[str, Any]):
        """Add RFID event to buffer"""
        self.rfid_buffer.append(event)
        station_id = event.get('station_id')
        if station_id:
            self.station_buffers[station_id]['rfid'].append(event)
    
    def add_pos_event(self, event: Dict[str, Any]):
        """Add POS event to buffer"""
        self.pos_buffer.append(event)
        station_id = event.get('station_id')
        if station_id:
            self.station_buffers[station_id]['pos'].append(event)
    
    def add_queue_event(self, event: Dict[str, Any]):
        """Add queue event to buffer"""
        self.queue_buffer.append(event)
        station_id = event.get('station_id')
        if station_id:
            self.station_buffers[station_id]['queue'].append(event)
    
    def add_product_recognition_event(self, event: Dict[str, Any]):
        """Add product recognition event to buffer"""
        self.product_recognition_buffer.append(event)
        station_id = event.get('station_id')
        if station_id:
            self.station_buffers[station_id]['recognition'].append(event)
    
    def update_inventory(self, event: Dict[str, Any]):
        """Update inventory snapshot"""
        self.inventory_buffer = event.get('inventory', {})
        logger.info(f"Inventory updated at {event.get('timestamp')}")
    
    def get_recent_events(self, station_id: str, event_type: str, 
                         seconds: int = None) -> List[Dict[str, Any]]:
        """Get recent events for a station"""
        if seconds is None:
            seconds = self.window_seconds
        
        buffer = self.station_buffers[station_id].get(event_type, deque())
        
        if not buffer:
            return []
        
        cutoff_time = datetime.now() - timedelta(seconds=seconds)
        recent_events = []
        
        for event in reversed(buffer):
            try:
                event_time = datetime.fromisoformat(event['timestamp'])
                if event_time >= cutoff_time:
                    recent_events.append(event)
                else:
                    break
            except:
                continue
        
        return recent_events
    
    def get_inventory_quantity(self, sku: str) -> int:
        """Get current inventory for a SKU"""
        return self.inventory_buffer.get(sku, 0)
    
    def clear_old_events(self):
        """Clean up old events (called periodically)"""
        cutoff_time = datetime.now() - timedelta(seconds=self.window_seconds * 2)
        
        # This is handled by maxlen in deque, but can add custom logic
        logger.debug("Buffer cleanup performed")