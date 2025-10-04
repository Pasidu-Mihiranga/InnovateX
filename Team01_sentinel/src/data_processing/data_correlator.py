# @algorithm Data Stream Correlation | Synchronize and correlate events across multiple data streams

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from src.utils.logger import setup_logger
from src.utils.helpers import parse_timestamp

logger = setup_logger(__name__)

class DataCorrelator:
    """Correlate events across different data streams"""
    
    def __init__(self, time_window: int = 10):
        self.time_window = time_window  # seconds
    
    def correlate_rfid_with_pos(self, rfid_events: List[Dict], pos_events: List[Dict]) -> List[Dict]:
        """Correlate RFID readings with POS transactions"""
        correlations = []
        
        for pos_event in pos_events:
            pos_time = parse_timestamp(pos_event['timestamp'])
            pos_sku = pos_event['sku']
            station_id = pos_event['station_id']
            
            # Find matching RFID events within time window
            matching_rfid = []
            for rfid_event in rfid_events:
                if rfid_event['station_id'] != station_id:
                    continue
                
                rfid_time = parse_timestamp(rfid_event['timestamp'])
                time_diff = abs((rfid_time - pos_time).total_seconds())
                
                if time_diff <= self.time_window and rfid_event['sku'] == pos_sku:
                    matching_rfid.append(rfid_event)
            
            correlations.append({
                'pos_event': pos_event,
                'rfid_events': matching_rfid,
                'match_found': len(matching_rfid) > 0
            })
        
        return correlations
    
    def find_events_in_window(self, target_time: str, events: List[Dict], 
                             window_seconds: int = None) -> List[Dict]:
        """Find all events within a time window"""
        if window_seconds is None:
            window_seconds = self.time_window
        
        target_dt = parse_timestamp(target_time)
        window_start = target_dt - timedelta(seconds=window_seconds)
        window_end = target_dt + timedelta(seconds=window_seconds)
        
        matching_events = []
        for event in events:
            event_dt = parse_timestamp(event['timestamp'])
            if window_start <= event_dt <= window_end:
                matching_events.append(event)
        
        return matching_events
    
    def correlate_product_recognition_with_pos(self, recognition_events: List[Dict], 
                                               pos_events: List[Dict]) -> List[Dict]:
        """Correlate product recognition with POS scans"""
        correlations = []
        
        for pos_event in pos_events:
            station_id = pos_event['station_id']
            pos_time = parse_timestamp(pos_event['timestamp'])
            
            # Find closest recognition event before POS scan
            closest_recognition = None
            min_time_diff = float('inf')
            
            for rec_event in recognition_events:
                if rec_event['station_id'] != station_id:
                    continue
                
                rec_time = parse_timestamp(rec_event['timestamp'])
                time_diff = (pos_time - rec_time).total_seconds()
                
                # Recognition should be before or very close to POS
                if -2 <= time_diff <= self.time_window and time_diff < min_time_diff:
                    min_time_diff = time_diff
                    closest_recognition = rec_event
            
            correlations.append({
                'pos_event': pos_event,
                'recognition_event': closest_recognition,
                'time_diff': min_time_diff if closest_recognition else None
            })
        
        return correlations
    
    def group_by_station(self, events: List[Dict]) -> Dict[str, List[Dict]]:
        """Group events by station ID"""
        station_groups = {}
        
        for event in events:
            station_id = event.get('station_id')
            if station_id:
                if station_id not in station_groups:
                    station_groups[station_id] = []
                station_groups[station_id].append(event)
        
        return station_groups
    
    def group_by_customer(self, pos_events: List[Dict]) -> Dict[str, List[Dict]]:
        """Group POS transactions by customer ID"""
        customer_groups = {}
        
        for event in pos_events:
            customer_id = event.get('customer_id')
            if customer_id:
                if customer_id not in customer_groups:
                    customer_groups[customer_id] = []
                customer_groups[customer_id].append(event)
        
        return customer_groups
    
    def calculate_transaction_duration(self, events: List[Dict]) -> float:
        """Calculate duration of a transaction session"""
        if len(events) < 2:
            return 0
        
        timestamps = [parse_timestamp(e['timestamp']) for e in events]
        timestamps.sort()
        
        duration = (timestamps[-1] - timestamps[0]).total_seconds()
        return duration