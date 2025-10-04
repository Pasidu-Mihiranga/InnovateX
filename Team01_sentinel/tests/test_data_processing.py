import unittest
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_processing import DataCleaner, DataCorrelator
from src.utils.helpers import parse_timestamp

class TestDataCleaner(unittest.TestCase):
    """Test data cleaning functions"""
    
    def setUp(self):
        self.cleaner = DataCleaner()
    
    def test_clean_valid_event(self):
        """Test cleaning a valid event"""
        
        event = {
            'timestamp': '2025-08-13T16:00:01',
            'station_id': 'SCC1',
            'sku': 'PRD_F_01'
        }
        
        result = self.cleaner.clean_event(event)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['timestamp'], '2025-08-13T16:00:01')
    
    def test_clean_event_missing_timestamp(self):
        """Test cleaning event without timestamp"""
        
        event = {
            'station_id': 'SCC1',
            'sku': 'PRD_F_01'
        }
        
        result = self.cleaner.clean_event(event)
        
        self.assertIsNone(result)
    
    def test_validate_numeric_ranges_valid(self):
        """Test validation of valid numeric values"""
        
        event = {
            'weight_g': 500,
            'price': 100,
            'accuracy': 0.85
        }
        
        result = self.cleaner.validate_numeric_ranges(event)
        
        self.assertTrue(result)
    
    def test_validate_numeric_ranges_invalid_weight(self):
        """Test validation of invalid weight"""
        
        event = {
            'weight_g': -100,
            'price': 100
        }
        
        result = self.cleaner.validate_numeric_ranges(event)
        
        self.assertFalse(result)
    
    def test_remove_duplicates(self):
        """Test duplicate removal"""
        
        events = [
            {'timestamp': '2025-08-13T16:00:01', 'station_id': 'SCC1'},
            {'timestamp': '2025-08-13T16:00:01', 'station_id': 'SCC1'},
            {'timestamp': '2025-08-13T16:00:02', 'station_id': 'SCC1'}
        ]
        
        result = self.cleaner.remove_duplicates(events)
        
        self.assertEqual(len(result), 2)

class TestDataCorrelator(unittest.TestCase):
    """Test data correlation"""
    
    def setUp(self):
        self.correlator = DataCorrelator(time_window=10)
    
    def test_correlate_rfid_with_pos(self):
        """Test correlation of RFID and POS events"""
        
        rfid_events = [
            {
                'timestamp': '2025-08-13T16:00:01',
                'station_id': 'SCC1',
                'sku': 'PRD_F_01'
            }
        ]
        
        pos_events = [
            {
                'timestamp': '2025-08-13T16:00:03',
                'station_id': 'SCC1',
                'sku': 'PRD_F_01'
            }
        ]
        
        result = self.correlator.correlate_rfid_with_pos(rfid_events, pos_events)
        
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0]['match_found'])
    
    def test_find_events_in_window(self):
        """Test finding events within time window"""
        
        target_time = '2025-08-13T16:00:05'
        
        events = [
            {'timestamp': '2025-08-13T16:00:01'},
            {'timestamp': '2025-08-13T16:00:06'},
            {'timestamp': '2025-08-13T16:00:15'}
        ]
        
        result = self.correlator.find_events_in_window(target_time, events, window_seconds=10)
        
        self.assertEqual(len(result), 2)
    
    def test_group_by_station(self):
        """Test grouping events by station"""
        
        events = [
            {'station_id': 'SCC1', 'sku': 'PRD_F_01'},
            {'station_id': 'SCC2', 'sku': 'PRD_F_02'},
            {'station_id': 'SCC1', 'sku': 'PRD_F_03'}
        ]
        
        result = self.correlator.group_by_station(events)
        
        self.assertEqual(len(result['SCC1']), 2)
        self.assertEqual(len(result['SCC2']), 1)

if __name__ == '__main__':
    unittest.main()