import unittest
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.event_generator import EventDetector

class TestEventDetector(unittest.TestCase):
    """Test event detector coordination"""
    
    def setUp(self):
        # Create sample products dataframe
        self.products_df = pd.DataFrame([
            {
                'SKU': 'PRD_F_01',
                'product_name': 'Test Product 1',
                'weight': 500,
                'price': 100,
                'barcode': '1234567890'
            },
            {
                'SKU': 'PRD_F_02',
                'product_name': 'Test Product 2',
                'weight': 1000,
                'price': 200,
                'barcode': '0987654321'
            }
        ])
        
        self.detector = EventDetector(self.products_df)
    
    def test_process_pos_event_weight_discrepancy(self):
        """Test POS event processing with weight discrepancy"""
        
        pos_event = {
            'timestamp': '2025-08-13T16:00:01',
            'station_id': 'SCC1',
            'customer_id': 'C001',
            'sku': 'PRD_F_01',
            'weight_g': 800,  # Expected 500g
            'price': 100,
            'barcode': '1234567890'
        }
        
        events = self.detector.process_pos_event(pos_event)
        
        self.assertGreater(len(events), 0)
        self.assertEqual(events[0]['event_name'], 'Weight Discrepancies')
    
    def test_process_queue_event_long_queue(self):
        """Test queue event processing"""
        
        queue_event = {
            'timestamp': '2025-08-13T16:00:01',
            'station_id': 'SCC1',
            'customer_count': 8,
            'average_dwell_time': 200
        }
        
        events = self.detector.process_queue_event(queue_event)
        
        self.assertGreater(len(events), 0)
        self.assertEqual(events[0]['event_name'], 'Long Queue Length')
    
    def test_initialize_inventory(self):
        """Test inventory initialization"""
        
        inventory = {
            'PRD_F_01': 100,
            'PRD_F_02': 150
        }
        
        self.detector.initialize_inventory(inventory)
        
        # Should not raise any errors
        self.assertTrue(True)
    
    def test_add_and_get_events(self):
        """Test event storage"""
        
        event = {
            'timestamp': '2025-08-13T16:00:01',
            'event_name': 'Test Event',
            'station_id': 'SCC1'
        }
        
        self.detector.add_event(event)
        
        all_events = self.detector.get_all_events()
        
        self.assertEqual(len(all_events), 1)
        self.assertEqual(all_events[0]['event_name'], 'Test Event')
    
    def test_clear_events(self):
        """Test clearing events"""
        
        event = {
            'timestamp': '2025-08-13T16:00:01',
            'event_name': 'Test Event',
            'station_id': 'SCC1'
        }
        
        self.detector.add_event(event)
        self.detector.clear_events()
        
        all_events = self.detector.get_all_events()
        
        self.assertEqual(len(all_events), 0)

if __name__ == '__main__':
    unittest.main()