"""
Test utilities for Project Sentinel
Helper functions to create mock data for testing
"""

from datetime import datetime
from typing import Dict, Any


def create_mock_rfid_event(
    timestamp: str = None,
    station_id: str = "SCC1",
    sku: str = "PRD_F_01",
    location: str = "IN_SCAN_AREA",
    status: str = "Active"
) -> Dict[str, Any]:
    """Create a mock RFID event for testing"""
    
    if timestamp is None:
        timestamp = datetime.now().isoformat()
    
    return {
        'timestamp': timestamp,
        'station_id': station_id,
        'status': status,
        'epc': f"E280116060000000000004486",
        'sku': sku,
        'location': location
    }


def create_mock_pos_event(
    timestamp: str = None,
    station_id: str = "SCC1",
    customer_id: str = "C001",
    sku: str = "PRD_F_01",
    price: float = 450.0,
    weight_g: float = 400.0,
    status: str = "Active"
) -> Dict[str, Any]:
    """Create a mock POS transaction for testing"""
    
    if timestamp is None:
        timestamp = datetime.now().isoformat()
    
    return {
        'timestamp': timestamp,
        'station_id': station_id,
        'status': status,
        'customer_id': customer_id,
        'sku': sku,
        'product_name': f"Product {sku}",
        'barcode': "4792024011001",
        'price': price,
        'weight_g': weight_g
    }


def create_mock_queue_event(
    timestamp: str = None,
    station_id: str = "SCC1",
    customer_count: int = 3,
    average_dwell_time: float = 150.0,
    status: str = "Active"
) -> Dict[str, Any]:
    """Create a mock queue monitoring event for testing"""
    
    if timestamp is None:
        timestamp = datetime.now().isoformat()
    
    return {
        'timestamp': timestamp,
        'station_id': station_id,
        'status': status,
        'customer_count': customer_count,
        'average_dwell_time': average_dwell_time
    }


def create_mock_product_recognition_event(
    timestamp: str = None,
    station_id: str = "SCC1",
    predicted_product: str = "PRD_F_01",
    accuracy: float = 0.85,
    status: str = "Active"
) -> Dict[str, Any]:
    """Create a mock product recognition event for testing"""
    
    if timestamp is None:
        timestamp = datetime.now().isoformat()
    
    return {
        'timestamp': timestamp,
        'station_id': station_id,
        'status': status,
        'predicted_product': predicted_product,
        'accuracy': accuracy
    }


def create_mock_inventory_event(
    timestamp: str = None,
    inventory_dict: Dict[str, int] = None
) -> Dict[str, Any]:
    """Create a mock inventory snapshot for testing"""
    
    if timestamp is None:
        timestamp = datetime.now().isoformat()
    
    if inventory_dict is None:
        inventory_dict = {
            'PRD_F_01': 100,
            'PRD_F_02': 80,
            'PRD_F_03': 50
        }
    
    return {
        'timestamp': timestamp,
        'inventory': inventory_dict
    }


def create_mock_products_dataframe():
    """Create a mock products DataFrame for testing"""
    import pandas as pd
    
    return pd.DataFrame([
        {
            'SKU': 'PRD_F_01',
            'product_name': 'Milk Powder 400g',
            'quantity': 100,
            'EPC_range': 'E280116060000000000001000-E280116060000000000001100',
            'barcode': '4792024011001',
            'weight': 400,
            'price': 450
        },
        {
            'SKU': 'PRD_F_02',
            'product_name': 'Bread Loaf',
            'quantity': 80,
            'EPC_range': 'E280116060000000000002000-E280116060000000000002100',
            'barcode': '4792024011002',
            'weight': 500,
            'price': 120
        },
        {
            'SKU': 'PRD_F_03',
            'product_name': 'Rice 5kg',
            'quantity': 50,
            'EPC_range': 'E280116060000000000003000-E280116060000000000003100',
            'barcode': '4792024011003',
            'weight': 5000,
            'price': 850
        }
    ])


def create_mock_customers_dataframe():
    """Create a mock customers DataFrame for testing"""
    import pandas as pd
    
    return pd.DataFrame([
        {
            'Customer_ID': 'C001',
            'Name': 'John Doe',
            'Age': 35,
            'Address': '123 Main St',
            'TP': '0771234567'
        },
        {
            'Customer_ID': 'C056',
            'Name': 'Jane Smith',
            'Age': 28,
            'Address': '456 Oak Ave',
            'TP': '0777654321'
        }
    ])


def assert_event_structure(event: Dict[str, Any], expected_fields: list):
    """Assert that an event has the expected structure"""
    for field in expected_fields:
        assert field in event, f"Missing required field: {field}"


def assert_detection_event(event: Dict[str, Any], event_name: str):
    """Assert that a detection event has correct structure"""
    required_fields = ['event_name', 'timestamp']
    assert_event_structure(event, required_fields)
    assert event['event_name'] == event_name, f"Expected {event_name}, got {event['event_name']}"


# Time-based utilities
def get_timestamp_offset(base_timestamp: str, offset_seconds: int) -> str:
    """Get a timestamp offset by specified seconds"""
    from datetime import datetime, timedelta
    
    dt = datetime.fromisoformat(base_timestamp)
    new_dt = dt + timedelta(seconds=offset_seconds)
    return new_dt.isoformat()


def create_time_series_events(event_creator, count: int, interval_seconds: int = 5):
    """Create a series of events at regular intervals"""
    base_time = datetime.now()
    events = []
    
    for i in range(count):
        timestamp = (base_time + timedelta(seconds=i * interval_seconds)).isoformat()
        events.append(event_creator(timestamp=timestamp))
    
    return events


# Validation utilities
def validate_jsonl_format(file_path: str) -> bool:
    """Validate that a file is in proper JSONL format"""
    import json
    
    try:
        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                if line.strip():
                    json.loads(line)
        return True
    except json.JSONDecodeError as e:
        print(f"Invalid JSON on line {line_num}: {e}")
        return False
    except Exception as e:
        print(f"Error validating file: {e}")
        return False


def compare_events(event1: Dict[str, Any], event2: Dict[str, Any], 
                  ignore_fields: list = None) -> bool:
    """Compare two events, optionally ignoring certain fields"""
    
    if ignore_fields is None:
        ignore_fields = []
    
    # Create copies without ignored fields
    e1_filtered = {k: v for k, v in event1.items() if k not in ignore_fields}
    e2_filtered = {k: v for k, v in event2.items() if k not in ignore_fields}
    
    return e1_filtered == e2_filtered


# Performance testing utilities
def measure_processing_time(func, *args, **kwargs):
    """Measure the execution time of a function"""
    import time
    
    start_time = time.time()
    result = func(*args, **kwargs)
    end_time = time.time()
    
    execution_time = end_time - start_time
    return result, execution_time


def create_bulk_test_events(event_type: str, count: int = 1000):
    """Create bulk events for performance testing"""
    
    event_creators = {
        'rfid': create_mock_rfid_event,
        'pos': create_mock_pos_event,
        'queue': create_mock_queue_event,
        'recognition': create_mock_product_recognition_event,
        'inventory': create_mock_inventory_event
    }
    
    creator = event_creators.get(event_type)
    if not creator:
        raise ValueError(f"Unknown event type: {event_type}")
    
    return create_time_series_events(creator, count, interval_seconds=1)


# Cleanup utilities
def cleanup_test_outputs():
    """Clean up test output files"""
    import shutil
    from pathlib import Path
    
    test_output_dir = Path(__file__).parent / "test_output"
    
    if test_output_dir.exists():
        shutil.rmtree(test_output_dir)
        test_output_dir.mkdir()


# Mock database for testing
class MockDatabase:
    """Mock database for testing without actual DB operations"""
    
    def __init__(self):
        self.data = {
            'rfid_events': [],
            'pos_transactions': [],
            'queue_events': [],
            'product_recognition': [],
            'detected_events': []
        }
    
    def insert_rfid_event(self, event):
        self.data['rfid_events'].append(event)
    
    def insert_pos_transaction(self, event):
        self.data['pos_transactions'].append(event)
    
    def insert_queue_event(self, event):
        self.data['queue_events'].append(event)
    
    def query_recent_events(self, table, station_id=None, limit=100):
        events = self.data.get(table, [])
        
        if station_id:
            events = [e for e in events if e.get('station_id') == station_id]
        
        return events[-limit:]
    
    def clear(self):
        for key in self.data:
            self.data[key] = []


# Test fixtures
class TestFixtures:
    """Common test fixtures"""
    
    @staticmethod
    def get_scan_avoidance_scenario():
        """Get events that should trigger scan avoidance"""
        base_time = "2025-08-13T16:00:00"
        
        return {
            'rfid_events': [
                create_mock_rfid_event(timestamp=base_time, sku='PRD_F_01'),
                create_mock_rfid_event(timestamp=get_timestamp_offset(base_time, 1), sku='PRD_F_02')
            ],
            'pos_events': [
                create_mock_pos_event(timestamp=get_timestamp_offset(base_time, 2), sku='PRD_F_01')
            ],
            'expected_unscanned': ['PRD_F_02']
        }
    
    @staticmethod
    def get_weight_discrepancy_scenario():
        """Get events that should trigger weight discrepancy"""
        return {
            'pos_event': create_mock_pos_event(
                sku='PRD_F_01',
                weight_g=800.0  # Expected 400g
            ),
            'expected_weight': 400,
            'actual_weight': 800
        }
    
    @staticmethod
    def get_long_queue_scenario():
        """Get events that should trigger long queue"""
        return {
            'queue_event': create_mock_queue_event(
                customer_count=8,  # Threshold is 5
                average_dwell_time=200
            ),
            'threshold': 5
        }