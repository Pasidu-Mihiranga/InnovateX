import unittest
import pandas as pd
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.algorithms import (
    ScanAvoidanceDetector,
    BarcodeSwitchingDetector,
    WeightDiscrepancyDetector,
    QueueAnalyzer,
    WaitTimeAnalyzer
)

class TestScanAvoidanceDetector(unittest.TestCase):
    """Test scan avoidance detection"""
    
    def setUp(self):
        self.detector = ScanAvoidanceDetector()
    
    def test_detect_scan_avoidance(self):
        """Test basic scan avoidance detection"""
        
        rfid_events = [
            {
                'timestamp': '2025-08-13T16:00:01',
                'station_id': 'SCC1',
                'sku': 'PRD_F_01',
                'location': 'IN_SCAN_AREA'
            },
            {
                'timestamp': '2025-08-13T16:00:02',
                'station_id': 'SCC1',
                'sku': 'PRD_F_02',
                'location': 'IN_SCAN_AREA'
            }
        ]
        
        pos_events = [
            {
                'timestamp': '2025-08-13T16:00:03',
                'station_id': 'SCC1',
                'sku': 'PRD_F_01',
                'customer_id': 'C001'
            }
        ]
        
        result = self.detector.detect(rfid_events, pos_events, 'SCC1')
        
        self.assertIsNotNone(result)
        self.assertEqual(result['event_name'], 'Scanner Avoidance')
        self.assertEqual(result['station_id'], 'SCC1')
    
    def test_no_scan_avoidance(self):
        """Test when all items are scanned"""
        
        rfid_events = [
            {
                'timestamp': '2025-08-13T16:00:01',
                'station_id': 'SCC1',
                'sku': 'PRD_F_01',
                'location': 'IN_SCAN_AREA'
            }
        ]
        
        pos_events = [
            {
                'timestamp': '2025-08-13T16:00:02',
                'station_id': 'SCC1',
                'sku': 'PRD_F_01',
                'customer_id': 'C001'
            }
        ]
        
        result = self.detector.detect(rfid_events, pos_events, 'SCC1')
        
        self.assertIsNone(result)

class TestWeightDiscrepancyDetector(unittest.TestCase):
    """Test weight discrepancy detection"""
    
    def setUp(self):
        # Create sample products dataframe
        self.products_df = pd.DataFrame([
            {'SKU': 'PRD_F_01', 'weight': 500, 'price': 100},
            {'SKU': 'PRD_F_02', 'weight': 1000, 'price': 200}
        ])
        
        self.detector = WeightDiscrepancyDetector(self.products_df)
    
    def test_detect_weight_discrepancy(self):
        """Test detection of weight mismatch"""
        
        pos_event = {
            'timestamp': '2025-08-13T16:00:01',
            'station_id': 'SCC1',
            'customer_id': 'C001',
            'sku': 'PRD_F_01',
            'weight_g': 700,  # Expected 500g
            'price': 100
        }
        
        result = self.detector.detect(pos_event)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['event_name'], 'Weight Discrepancies')
    
    def test_no_weight_discrepancy(self):
        """Test when weight is within tolerance"""
        
        pos_event = {
            'timestamp': '2025-08-13T16:00:01',
            'station_id': 'SCC1',
            'customer_id': 'C001',
            'sku': 'PRD_F_01',
            'weight_g': 510,  # Within tolerance of 500g
            'price': 100
        }
        
        result = self.detector.detect(pos_event)
        
        self.assertIsNone(result)

class TestQueueAnalyzer(unittest.TestCase):
    """Test queue analysis"""
    
    def setUp(self):
        self.analyzer = QueueAnalyzer(threshold=5)
    
    def test_detect_long_queue(self):
        """Test detection of long queue"""
        
        queue_event = {
            'timestamp': '2025-08-13T16:00:01',
            'station_id': 'SCC1',
            'customer_count': 8,
            'average_dwell_time': 200
        }
        
        result = self.analyzer.detect_long_queue(queue_event)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['event_name'], 'Long Queue Length')
        self.assertEqual(result['num_of_customers'], 8)
    
    def test_normal_queue(self):
        """Test when queue is normal"""
        
        queue_event = {
            'timestamp': '2025-08-13T16:00:01',
            'station_id': 'SCC1',
            'customer_count': 3,
            'average_dwell_time': 150
        }
        
        result = self.analyzer.detect_long_queue(queue_event)
        
        self.assertIsNone(result)

class TestWaitTimeAnalyzer(unittest.TestCase):
    """Test wait time analysis"""
    
    def setUp(self):
        self.analyzer = WaitTimeAnalyzer(threshold=300)
    
    def test_detect_long_wait(self):
        """Test detection of long wait time"""
        
        queue_event = {
            'timestamp': '2025-08-13T16:00:01',
            'station_id': 'SCC1',
            'customer_count': 5,
            'average_dwell_time': 400
        }
        
        result = self.analyzer.detect_long_wait_time(queue_event)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['event_name'], 'Long Wait Time')
        self.assertEqual(result['wait_time_seconds'], 400)
    
    def test_normal_wait(self):
        """Test when wait time is acceptable"""
        
        queue_event = {
            'timestamp': '2025-08-13T16:00:01',
            'station_id': 'SCC1',
            'customer_count': 3,
            'average_dwell_time': 200
        }
        
        result = self.analyzer.detect_long_wait_time(queue_event)
        
        self.assertIsNone(result)

if __name__ == '__main__':
    unittest.main()