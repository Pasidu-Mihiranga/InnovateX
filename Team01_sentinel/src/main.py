#!/usr/bin/env python3
"""
Main application for Project Sentinel
Orchestrates data ingestion, processing, and event detection
"""

import sys
import time
import pandas as pd
from pathlib import Path
from typing import Dict, Any
import signal

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config.settings import *
from src.utils.logger import setup_logger
from src.data_ingestion import StreamClient, DataParser, DataBuffer
from src.data_processing import DataCleaner, DataCorrelator
from src.event_generator import EventDetector, EventWriter
from src.database.db_manager import DatabaseManager

logger = setup_logger(__name__, "main.log")

class SentinelSystem:
    """Main system orchestrator"""
    
    def __init__(self, products_csv: Path, customers_csv: Path, output_path: Path):
        logger.info("Initializing Project Sentinel System")
        
        # Load product and customer data
        self.products_df = pd.read_csv(products_csv)
        self.customers_df = pd.read_csv(customers_csv)
        
        logger.info(f"Loaded {len(self.products_df)} products and {len(self.customers_df)} customers")
        
        # Initialize components
        self.stream_client = StreamClient()
        self.data_parser = DataParser()
        self.data_buffer = DataBuffer(window_seconds=60)
        self.data_cleaner = DataCleaner()
        self.data_correlator = DataCorrelator()
        self.event_detector = EventDetector(self.products_df)
        self.db = DatabaseManager()
        
        self.output_path = output_path
        self.running = True
        
        # Statistics
        self.stats = {
            'events_processed': 0,
            'events_detected': 0,
            'rfid_events': 0,
            'pos_events': 0,
            'queue_events': 0,
            'recognition_events': 0,
            'inventory_updates': 0
        }
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            logger.info("Received shutdown signal")
            self.running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def process_event(self, event: Dict[str, Any]):
        """Process a single event from the stream"""
        
        dataset = self.data_parser.identify_dataset(event)
        
        if not dataset:
            return
        
        self.stats['events_processed'] += 1
        
        # Route to appropriate processor
        if dataset == 'RFID_data':
            self.process_rfid_event(event)
        elif dataset == 'POS_Transactions':
            self.process_pos_event(event)
        elif dataset == 'Queue_monitor':
            self.process_queue_event(event)
        elif dataset == 'Product_recognism':
            self.process_recognition_event(event)
        elif dataset == 'Current_inventory_data':
            self.process_inventory_event(event)
    
    def process_rfid_event(self, event: Dict[str, Any]):
        """Process RFID reading event"""
        
        parsed = self.data_parser.parse_rfid_event(event)
        if not parsed:
            return
        
        # Clean data
        cleaned = self.data_cleaner.clean_event(parsed)
        if not cleaned:
            return
        
        # Add to buffer
        self.data_buffer.add_rfid_event(cleaned)
        
        # Store in database
        self.db.insert_rfid_event(cleaned)
        
        self.stats['rfid_events'] += 1
        
        # Check for scan avoidance
        station_id = cleaned['station_id']
        detected = self.event_detector.process_rfid_events(
            self.data_buffer.get_recent_events(station_id, 'rfid', 10),
            self.data_buffer.get_recent_events(station_id, 'pos', 10),
            station_id
        )
        
        for evt in detected:
            self.event_detector.add_event(evt)
            self.stats['events_detected'] += 1
    
    def process_pos_event(self, event: Dict[str, Any]):
        """Process POS transaction event"""
        
        parsed = self.data_parser.parse_pos_event(event)
        if not parsed:
            return
        
        # Clean data
        cleaned = self.data_cleaner.clean_event(parsed)
        if not cleaned:
            return
        
        # Validate ranges
        if not self.data_cleaner.validate_numeric_ranges(cleaned):
            logger.warning(f"Invalid numeric values in POS event: {cleaned}")
            return
        
        # Add to buffer
        self.data_buffer.add_pos_event(cleaned)
        
        # Store in database
        self.db.insert_pos_transaction(cleaned)
        
        self.stats['pos_events'] += 1
        
        # Get correlated recognition event
        station_id = cleaned['station_id']
        recognition_events = self.data_buffer.get_recent_events(station_id, 'recognition', 5)
        
        # Detect issues
        detected = self.event_detector.process_pos_event(
            cleaned,
            recognition_events[0] if recognition_events else None
        )
        
        for evt in detected:
            self.event_detector.add_event(evt)
            self.stats['events_detected'] += 1
        
        # Check for system crashes
        pos_events = self.data_buffer.get_recent_events(station_id, 'pos', 10)
        crash_detected = self.event_detector.process_system_status(pos_events, station_id)
        
        for evt in crash_detected:
            self.event_detector.add_event(evt)
            self.stats['events_detected'] += 1
    
    def process_queue_event(self, event: Dict[str, Any]):
        """Process queue monitoring event"""
        
        parsed = self.data_parser.parse_queue_event(event)
        if not parsed:
            return
        
        # Clean data
        cleaned = self.data_cleaner.clean_event(parsed)
        if not cleaned:
            return
        
        # Add to buffer
        self.data_buffer.add_queue_event(cleaned)
        
        # Store in database
        self.db.insert_queue_event(cleaned)
        
        self.stats['queue_events'] += 1
        
        # Detect queue issues
        detected = self.event_detector.process_queue_event(cleaned)
        
        for evt in detected:
            self.event_detector.add_event(evt)
            self.stats['events_detected'] += 1
        
        # Check optimization opportunities (every 10 queue events)
        if self.stats['queue_events'] % 10 == 0:
            all_queue_events = []
            for station in ALL_STATIONS:
                all_queue_events.extend(
                    self.data_buffer.get_recent_events(station, 'queue', 30)
                )
            
            if all_queue_events:
                optimizations = self.event_detector.process_optimization(all_queue_events)
                
                for evt in optimizations:
                    self.event_detector.add_event(evt)
                    self.stats['events_detected'] += 1
    
    def process_recognition_event(self, event: Dict[str, Any]):
        """Process product recognition event"""
        
        parsed = self.data_parser.parse_product_recognition_event(event)
        if not parsed:
            return
        
        # Clean data
        cleaned = self.data_cleaner.clean_event(parsed)
        if not cleaned:
            return
        
        # Add to buffer
        self.data_buffer.add_product_recognition_event(cleaned)
        
        self.stats['recognition_events'] += 1
    
    def process_inventory_event(self, event: Dict[str, Any]):
        """Process inventory snapshot event"""
        
        parsed = self.data_parser.parse_inventory_event(event)
        if not parsed:
            return
        
        # Update buffer
        self.data_buffer.update_inventory(parsed)
        
        self.stats['inventory_updates'] += 1
        
        # Initialize or check inventory
        inventory = parsed.get('inventory', {})
        timestamp = parsed.get('timestamp')
        
        if self.stats['inventory_updates'] == 1:
            # First snapshot - initialize
            self.event_detector.initialize_inventory(inventory)
            logger.info("Initialized inventory tracking")
        else:
            # Check for discrepancies
            discrepancies = self.event_detector.check_inventory(inventory, timestamp)
            
            for evt in discrepancies:
                self.event_detector.add_event(evt)
                self.stats['events_detected'] += 1
    
    def run(self):
        """Main run loop"""
        
        self.setup_signal_handlers()
        
        logger.info("Connecting to streaming server...")
        
        if not self.stream_client.connect():
            logger.error("Failed to connect to streaming server")
            return False
        
        logger.info("Connected! Starting event processing...")
        
        try:
            event_count = 0
            last_stats_time = time.time()
            
            for event in self.stream_client.read_events():
                if not self.running:
                    break
                
                self.process_event(event)
                event_count += 1
                
                # Print statistics every 100 events
                if event_count % 100 == 0:
                    current_time = time.time()
                    elapsed = current_time - last_stats_time
                    rate = 100 / elapsed if elapsed > 0 else 0
                    
                    logger.info(f"Processed {event_count} events | Rate: {rate:.1f} events/s | Detected: {self.stats['events_detected']}")
                    last_stats_time = current_time
                
                # Periodic buffer cleanup
                if event_count % 500 == 0:
                    self.data_buffer.clear_old_events()
        
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        except Exception as e:
            logger.error(f"Error during processing: {e}", exc_info=True)
        finally:
            self.shutdown()
        
        return True
    
    def shutdown(self):
        """Shutdown system and write results"""
        
        logger.info("Shutting down system...")
        
        # Write detected events
        all_events = self.event_detector.get_all_events()
        
        if all_events:
            EventWriter.write_events(all_events, self.output_path)
            logger.info(f"Wrote {len(all_events)} events to {self.output_path}")
        else:
            logger.warning("No events detected")
        
        # Print final statistics
        logger.info("="*60)
        logger.info("FINAL STATISTICS")
        logger.info("="*60)
        for key, value in self.stats.items():
            logger.info(f"{key}: {value}")
        logger.info("="*60)
        
        # Close database
        self.db.close()
        
        logger.info("Shutdown complete")

def main():
    """Main entry point"""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Project Sentinel - Retail Intelligence System")
    parser.add_argument('--products', type=Path, default=DATA_DIR / 'input' / 'products_list.csv',
                       help='Path to products CSV')
    parser.add_argument('--customers', type=Path, default=DATA_DIR / 'input' / 'customer_data.csv',
                       help='Path to customers CSV')
    parser.add_argument('--output', type=Path, default=EVIDENCE_DIR / 'output' / 'test' / 'events.jsonl',
                       help='Path to output events.jsonl')
    parser.add_argument('--host', type=str, default=STREAM_HOST,
                       help='Streaming server host')
    parser.add_argument('--port', type=int, default=STREAM_PORT,
                       help='Streaming server port')
    
    args = parser.parse_args()
    
    # Update global config
    import src.config.settings as settings
    settings.STREAM_HOST = args.host
    settings.STREAM_PORT = args.port
    
    # Create system
    system = SentinelSystem(
        products_csv=args.products,
        customers_csv=args.customers,
        output_path=args.output
    )
    
    # Run
    success = system.run()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()