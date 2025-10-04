from typing import Dict, Any, List
import pandas as pd
from src.utils.logger import setup_logger
from src.algorithms import (
    ScanAvoidanceDetector,
    BarcodeSwitchingDetector,
    WeightDiscrepancyDetector,
    InventoryChecker,
    QueueAnalyzer,
    WaitTimeAnalyzer,
    SystemCrashDetector,
    StaffingOptimizer
)

logger = setup_logger(__name__)

class EventDetector:
    """Coordinate all detection algorithms"""
    
    def __init__(self, products_df: pd.DataFrame):
        self.scan_avoidance = ScanAvoidanceDetector()
        self.barcode_switching = BarcodeSwitchingDetector(products_df)
        self.weight_discrepancy = WeightDiscrepancyDetector(products_df)
        self.inventory_checker = InventoryChecker()
        self.queue_analyzer = QueueAnalyzer()
        self.wait_time_analyzer = WaitTimeAnalyzer()
        self.system_crash_detector = SystemCrashDetector()
        self.optimizer = StaffingOptimizer()
        
        self.detected_events = []
    
    def process_pos_event(self, pos_event: Dict[str, Any], 
                         recognition_event: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Process POS event and detect issues"""
        events = []
        
        # Check barcode switching
        barcode_event = self.barcode_switching.detect(pos_event, recognition_event)
        if barcode_event:
            events.append(barcode_event)
        
        # Check weight discrepancy
        weight_event = self.weight_discrepancy.detect(pos_event)
        if weight_event:
            events.append(weight_event)
        
        # Record sale for inventory
        self.inventory_checker.record_sale(pos_event['sku'])
        
        return events
    
    def process_queue_event(self, queue_event: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process queue event and detect issues"""
        events = []
        
        # Check long queue
        long_queue = self.queue_analyzer.detect_long_queue(queue_event)
        if long_queue:
            events.append(long_queue)
        
        # Check long wait time
        long_wait = self.wait_time_analyzer.detect_long_wait_time(queue_event)
        if long_wait:
            events.append(long_wait)
        
        return events
    
    def process_rfid_events(self, rfid_events: List[Dict[str, Any]], 
                           pos_events: List[Dict[str, Any]], 
                           station_id: str) -> List[Dict[str, Any]]:
        """Process RFID events for scan avoidance"""
        events = []
        
        scan_avoid = self.scan_avoidance.detect(rfid_events, pos_events, station_id)
        if scan_avoid:
            events.append(scan_avoid)
        
        return events
    
    def process_system_status(self, pos_events: List[Dict[str, Any]], 
                             station_id: str) -> List[Dict[str, Any]]:
        """Process system status for crashes"""
        events = []
        
        crash = self.system_crash_detector.detect(pos_events, station_id)
        if crash:
            events.append(crash)
        
        return events
    
    def process_optimization(self, queue_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process optimization recommendations"""
        events = []
        
        # Staffing recommendations
        staffing = self.optimizer.analyze_staffing_needs(queue_events)
        events.extend(staffing)
        
        # Station recommendations
        station_actions = self.optimizer.recommend_station_action(queue_events)
        events.extend(station_actions)
        
        return events
    
    def check_inventory(self, actual_inventory: Dict[str, int], 
                       timestamp: str) -> List[Dict[str, Any]]:
        """Check inventory discrepancies"""
        return self.inventory_checker.check_discrepancy(actual_inventory, timestamp)
    
    def initialize_inventory(self, inventory_snapshot: Dict[str, int]):
        """Initialize inventory tracking"""
        self.inventory_checker.initialize_inventory(inventory_snapshot)
    
    def add_event(self, event: Dict[str, Any]):
        """Add detected event to list"""
        if event:
            self.detected_events.append(event)
            logger.info(f"Event detected: {event.get('event_name')} at {event.get('timestamp')}")
    
    def get_all_events(self) -> List[Dict[str, Any]]:
        """Get all detected events"""
        return self.detected_events
    
    def clear_events(self):
        """Clear detected events"""
        self.detected_events = []