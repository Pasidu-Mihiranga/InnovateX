# Centralized configuration for thresholds and parameters

import os
from pathlib import Path

# ------------------------
# Project Paths
# ------------------------
PROJECT_ROOT = Path(__file__).parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
DATA_DIR = PROJECT_ROOT / "data"
EVIDENCE_DIR = PROJECT_ROOT / "evidence"
LOGS_DIR = PROJECT_ROOT / "logs"

# ------------------------
# Streaming Server Configuration
# ------------------------
STREAM_HOST = os.getenv("STREAM_HOST", "127.0.0.1")
STREAM_PORT = int(os.getenv("STREAM_PORT", "8765"))

# ------------------------
# Station Configuration
# ------------------------
SELF_CHECKOUT_STATIONS = os.getenv("SELF_CHECKOUT_STATIONS", "SCC1,SCC2,SCC3,SCC4").split(",")
REGULAR_COUNTER = os.getenv("REGULAR_COUNTER", "RC1")
ALL_STATIONS = SELF_CHECKOUT_STATIONS + [REGULAR_COUNTER]

# ------------------------
# Event Detection Thresholds
# ------------------------

# Scan Avoidance Detection
SCAN_AVOIDANCE_TIME_WINDOW = int(os.getenv("SCAN_AVOIDANCE_TIME_WINDOW", "10"))  # seconds
RFID_POS_MISMATCH_THRESHOLD = int(os.getenv("RFID_POS_MISMATCH_THRESHOLD", "1"))  # Allow 1 item difference

# Barcode Switching Detection
PRICE_VARIANCE_THRESHOLD = float(os.getenv("PRICE_VARIANCE_THRESHOLD", "0.3"))       # 30% price difference threshold
WEIGHT_VARIANCE_THRESHOLD = float(os.getenv("WEIGHT_VARIANCE_THRESHOLD", "0.2"))      # 20% weight difference threshold
EVENT_COOLDOWN_SECONDS = int(os.getenv("EVENT_COOLDOWN_SECONDS", "30"))          # 30 seconds cooldown for repeated events

# Weight Discrepancy Detection
WEIGHT_TOLERANCE_GRAMS = int(os.getenv("WEIGHT_TOLERANCE_GRAMS", "50"))          # Allow 50g tolerance
WEIGHT_MISMATCH_PERCENTAGE = float(os.getenv("WEIGHT_MISMATCH_PERCENTAGE", "0.15"))    # 15% tolerance

# Queue Management
LONG_QUEUE_THRESHOLD = int(os.getenv("LONG_QUEUE_THRESHOLD", "5"))             # customers
LONG_WAIT_TIME_THRESHOLD = int(os.getenv("LONG_WAIT_TIME_THRESHOLD", "300"))       # seconds (5 minutes)
TARGET_CUSTOMERS_PER_STATION = int(os.getenv("TARGET_CUSTOMERS_PER_STATION", "6"))     # Optimal ratio

# System Performance
SYSTEM_CRASH_DETECTION_WINDOW = int(os.getenv("SYSTEM_CRASH_DETECTION_WINDOW", "60"))   # seconds
CONSECUTIVE_ERROR_THRESHOLD = int(os.getenv("CONSECUTIVE_ERROR_THRESHOLD", "3"))

# Inventory Management
INVENTORY_CHECK_INTERVAL = int(os.getenv("INVENTORY_CHECK_INTERVAL", "600"))       # 10 minutes
INVENTORY_DISCREPANCY_THRESHOLD = int(os.getenv("INVENTORY_DISCREPANCY_THRESHOLD", "5"))  # units

# Product Recognition
MIN_PRODUCT_RECOGNITION_ACCURACY = float(os.getenv("MIN_PRODUCT_RECOGNITION_ACCURACY", "0.7"))  # 70%

# Database
DB_PATH = Path(os.getenv("DB_PATH", str(PROJECT_ROOT / "store_data.db")))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
