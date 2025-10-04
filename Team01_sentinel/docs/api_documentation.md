**File Name:** `api_documentation.md`
```markdown
# API Documentation

## Event Data Formats

### RFID Event
```json
{
  "timestamp": "2025-08-13T16:00:01",
  "station_id": "SCC1",
  "status": "Active",
  "epc": "E280116060000000000004486",
  "sku": "PRD_F_01",
  "location": "IN_SCAN_AREA"
}
POS Transaction
json{
  "timestamp": "2025-08-13T16:00:02",
  "station_id": "SCC1",
  "status": "Active",
  "customer_id": "C001",
  "sku": "PRD_F_01",
  "product_name": "Milk Powder",
  "barcode": "4792024011001",
  "price": 450.0,
  "weight_g": 400.0
}
Queue Event
json{
  "timestamp": "2025-08-13T16:00:03",
  "station_id": "SCC1",
  "status": "Active",
  "customer_count": 5,
  "average_dwell_time": 200.0
}
Product Recognition
json{
  "timestamp": "2025-08-13T16:00:04",
  "station_id": "SCC1",
  "status": "Active",
  "predicted_product": "PRD_F_01",
  "accuracy": 0.95
}
Inventory Snapshot
json{
  "timestamp": "2025-08-13T16:00:00",
  "data": {
    "PRD_F_01": 100,
    "PRD_F_02": 80,
    "PRD_F_03": 50
  }
}

Output Event Format
json{
  "timestamp": "2025-08-13T16:00:05",
  "event_id": "E001",
  "event_data": {
    "event_name": "Scanner Avoidance",
    "station_id": "SCC1",
    "customer_id": "C001",
    "product_sku": "PRD_F_01"
  }
}

API Classes
StreamClient
Purpose: Connect to streaming server and receive events
Usage:
pythonfrom src.data_ingestion import StreamClient

client = StreamClient(host="127.0.0.1", port=8765)

if client.connect():
    for event in client.read_events():
        print(event)
    client.close()
Methods:

connect() → bool: Establish connection
read_events() → Iterator[Dict]: Stream events
close() → None: Close connection


DataParser
Purpose: Parse and categorize incoming events
Usage:
pythonfrom src.data_ingestion import DataParser

parser = DataParser()

# Identify dataset
dataset = parser.identify_dataset(event)

# Parse by type
if dataset == 'RFID_data':
    parsed = parser.parse_rfid_event(event)
elif dataset == 'POS_Transactions':
    parsed = parser.parse_pos_event(event)
elif dataset == 'Queue_monitor':
    parsed = parser.parse_queue_event(event)
Methods:

identify_dataset(event) → str
parse_rfid_event(event) → Dict
parse_pos_event(event) → Dict
parse_queue_event(event) → Dict
parse_product_recognition_event(event) → Dict
parse_inventory_event(event) → Dict


DataBuffer
Purpose: Store recent events in memory
Usage:
pythonfrom src.data_ingestion import DataBuffer

buffer = DataBuffer(window_seconds=60)

# Add events
buffer.add_rfid_event(rfid_event)
buffer.add_pos_event(pos_event)
buffer.add_queue_event(queue_event)

# Retrieve recent events
recent_rfid = buffer.get_recent_events("SCC1", "rfid", seconds=10)
recent_pos = buffer.get_recent_events("SCC1", "pos", seconds=10)

# Get inventory
quantity = buffer.get_inventory_quantity("PRD_F_01")
Methods:

add_rfid_event(event) → None
add_pos_event(event) → None
add_queue_event(event) → None
update_inventory(event) → None
get_recent_events(station_id, event_type, seconds) → List[Dict]
get_inventory_quantity(sku) → int


Detection Algorithms
ScanAvoidanceDetector
pythonfrom src.algorithms import ScanAvoidanceDetector

detector = ScanAvoidanceDetector(time_window=10)
result = detector.detect(rfid_events, pos_events, "SCC1")
BarcodeSwitchingDetector
pythonfrom src.algorithms import BarcodeSwitchingDetector

detector = BarcodeSwitchingDetector(products_df)
result = detector.detect(pos_event, recognition_event)
WeightDiscrepancyDetector
pythonfrom src.algorithms import WeightDiscrepancyDetector

detector = WeightDiscrepancyDetector(products_df)
result = detector.detect(pos_event)
QueueAnalyzer
pythonfrom src.algorithms import QueueAnalyzer

analyzer = QueueAnalyzer(threshold=5)
result = analyzer.detect_long_queue(queue_event)
WaitTimeAnalyzer
pythonfrom src.algorithms import WaitTimeAnalyzer

analyzer = WaitTimeAnalyzer(threshold=300)
result = analyzer.detect_long_wait_time(queue_event)
InventoryChecker
pythonfrom src.algorithms import InventoryChecker

checker = InventoryChecker(threshold=5)
checker.initialize_inventory(inventory_dict)
checker.record_sale("PRD_F_01", quantity=1)
discrepancies = checker.check_discrepancy(actual_inventory, timestamp)

EventDetector
Purpose: Coordinate all detection algorithms
Usage:
pythonfrom src.event_generator import EventDetector

detector = EventDetector(products_df)

# Initialize inventory
detector.initialize_inventory(inventory_snapshot)

# Process events
events = detector.process_pos_event(pos_event, recognition_event)
events = detector.process_queue_event(queue_event)
events = detector.process_rfid_events(rfid_list, pos_list, "SCC1")

# Get all detected events
all_events = detector.get_all_events()
Methods:

initialize_inventory(snapshot) → None
process_pos_event(pos, recognition) → List[Dict]
process_queue_event(queue) → List[Dict]
process_rfid_events(rfid, pos, station) → List[Dict]
check_inventory(actual, timestamp) → List[Dict]
get_all_events() → List[Dict]


EventWriter
Purpose: Write events to JSONL file
Usage:
pythonfrom src.event_generator import EventWriter
from pathlib import Path

events = detector.get_all_events()
output_path = Path("evidence/output/test/events.jsonl")

EventWriter.write_events(events, output_path)
Methods:

write_events(events, path) → None
append_event(event, path, event_id) → None


DatabaseManager
Purpose: Manage SQLite database operations
Usage:
pythonfrom src.database import DatabaseManager

db = DatabaseManager()

# Insert events
db.insert_pos_transaction(pos_event)
db.insert_rfid_event(rfid_event)
db.insert_queue_event(queue_event)

# Query events
recent_pos = db.query_recent_events("pos_transactions", "SCC1", limit=50)
all_queue = db.query_recent_events("queue_events", limit=100)

# Close
db.close()
Methods:

insert_rfid_event(event) → None
insert_pos_transaction(event) → None
insert_queue_event(event) → None
query_recent_events(table, station_id, limit) → List[Dict]
close() → None


Configuration
Edit src/config/settings.py:
python# Streaming Server
STREAM_HOST = "127.0.0.1"
STREAM_PORT = 8765

# Stations
SELF_CHECKOUT_STATIONS = ["SCC1", "SCC2", "SCC3", "SCC4"]
REGULAR_COUNTER = "RC1"

# Detection Thresholds
SCAN_AVOIDANCE_TIME_WINDOW = 10
PRICE_VARIANCE_THRESHOLD = 0.3
WEIGHT_VARIANCE_THRESHOLD = 0.2
WEIGHT_TOLERANCE_GRAMS = 50
LONG_QUEUE_THRESHOLD = 5
LONG_WAIT_TIME_THRESHOLD = 300
INVENTORY_DISCREPANCY_THRESHOLD = 5
TARGET_CUSTOMERS_PER_STATION = 6

# Database
DB_PATH = PROJECT_ROOT / "store_data.db"

# Logging
LOG_LEVEL = "INFO"

Testing
pythonfrom tests.test_utils import (
    create_mock_rfid_event,
    create_mock_pos_event,
    create_mock_queue_event,
    create_mock_products_dataframe
)

# Create mock events
rfid = create_mock_rfid_event("2025-08-13T16:00:01", "SCC1", "PRD_F_01")
pos = create_mock_pos_event("2025-08-13T16:00:02", "SCC1", "C001", "PRD_F_01", 450, 400)
queue = create_mock_queue_event("2025-08-13T16:00:03", "SCC1", 5, 200)

# Create mock data
products_df = create_mock_products_dataframe()

Error Codes
CodeDescriptionSolutionE_CONN_001Connection failedCheck server is running, verify host:portE_PARSE_001Invalid JSONCheck data formatE_DB_001Database errorCheck file permissions, disk spaceE_FILE_001Cannot write fileCheck directory exists and is writable

Command Reference
Run System
bash# Start streaming server
python data/streaming-server/stream_server.py --port 8765 --speed 10

# Run detection system
python src/main.py

# Run dashboard
streamlit run src/dashboard/app.py

# Run automated demo
python evidence/executables/run_demo.py
Run Tests
bash# All tests
pytest tests/ -v

# Specific test file
pytest tests/test_algorithms.py -v

# With coverage
pytest tests/ --cov=src
Check Logs
bash# View main log
cat logs/main.log

# View stream client log
cat logs/stream_client.log

# Tail live logs
tail -f logs/main.log

Quick Examples
Complete Detection Pipeline
pythonimport pandas as pd
from src.data_ingestion import StreamClient, DataParser, DataBuffer
from src.event_generator import EventDetector, EventWriter
from pathlib import Path

# Load product catalog
products_df = pd.read_csv("data/input/products_list.csv")

# Initialize components
client = StreamClient()
parser = DataParser()
buffer = DataBuffer(window_seconds=60)
detector = EventDetector(products_df)

# Connect and process
if client.connect():
    for event in client.read_events():
        dataset = parser.identify_dataset(event)
        
        if dataset == 'POS_Transactions':
            parsed = parser.parse_pos_event(event)
            buffer.add_pos_event(parsed)
            events = detector.process_pos_event(parsed)
            
            for evt in events:
                detector.add_event(evt)
    
    # Write results
    all_events = detector.get_all_events()
    output = Path("evidence/output/test/events.jsonl")
    EventWriter.write_events(all_events, output)
    
    client.close()

Support

Documentation: docs/
Examples: notebooks/
Tests: tests/
Issues: Check logs in logs/

