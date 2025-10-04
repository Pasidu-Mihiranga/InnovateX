# Project Sentinel - Configuration Guide

## Overview
This document explains how to configure Project Sentinel using environment variables instead of hardcoded values.

## Configuration Methods

### 1. Environment Variables (Recommended)
All configuration values can be set using environment variables. This allows you to:
- Run the system in different environments (development, production, testing)
- Change database locations without modifying code
- Adjust thresholds and parameters dynamically
- Configure different streaming server endpoints

### 2. Configuration File (.env)
For easier management, you can create a `.env` file in the project root directory:

```bash
# Copy the example file
cp .env.example .env

# Edit with your values
nano .env  # or use your preferred editor
```

**Note:** Make sure to install `python-dotenv` if you want to use .env files:
```bash
pip install python-dotenv
```

Then add this to the top of `src/config/settings.py`:
```python
from dotenv import load_dotenv
load_dotenv()
```

## Available Configuration Options

### Streaming Server Configuration
```bash
STREAM_HOST=127.0.0.1        # Streaming server hostname or IP
STREAM_PORT=8765             # Streaming server port
```

### Station Configuration
```bash
SELF_CHECKOUT_STATIONS=SCC1,SCC2,SCC3,SCC4  # Comma-separated station IDs
REGULAR_COUNTER=RC1                          # Regular counter ID
```

### Database Configuration
```bash
DB_PATH=store_data.db        # Database file path (absolute or relative)
```
Examples:
- Relative: `DB_PATH=store_data.db`
- Absolute: `DB_PATH=/var/data/sentinel/store.db`
- Windows: `DB_PATH=C:\data\sentinel\store.db`

### Event Detection Thresholds

#### Scan Avoidance Detection
```bash
SCAN_AVOIDANCE_TIME_WINDOW=10      # Time window in seconds
RFID_POS_MISMATCH_THRESHOLD=1      # Allowed item difference
```

#### Barcode Switching Detection
```bash
PRICE_VARIANCE_THRESHOLD=0.3        # 30% price difference threshold
WEIGHT_VARIANCE_THRESHOLD=0.2       # 20% weight difference threshold
EVENT_COOLDOWN_SECONDS=30           # Cooldown for repeated events
```

#### Weight Discrepancy Detection
```bash
WEIGHT_TOLERANCE_GRAMS=50           # Tolerance in grams
WEIGHT_MISMATCH_PERCENTAGE=0.15     # 15% tolerance
```

#### Queue Management
```bash
LONG_QUEUE_THRESHOLD=5              # Maximum customers before alert
LONG_WAIT_TIME_THRESHOLD=300        # Max wait time in seconds (5 min)
TARGET_CUSTOMERS_PER_STATION=6      # Optimal customer ratio
```

#### System Performance
```bash
SYSTEM_CRASH_DETECTION_WINDOW=60    # Detection window in seconds
CONSECUTIVE_ERROR_THRESHOLD=3       # Error threshold before alert
```

#### Inventory Management
```bash
INVENTORY_CHECK_INTERVAL=600            # Check interval in seconds (10 min)
INVENTORY_DISCREPANCY_THRESHOLD=5       # Units threshold
```

#### Product Recognition
```bash
MIN_PRODUCT_RECOGNITION_ACCURACY=0.7    # Minimum accuracy (70%)
```

### Logging Configuration
```bash
LOG_LEVEL=INFO                      # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

## Usage Examples

### Example 1: Running with Different Database
```bash
# Linux/Mac
export DB_PATH=/mnt/storage/sentinel_production.db
python src/main.py

# Windows
set DB_PATH=D:\sentinel\production.db
python src/main.py
```

### Example 2: Running with Different Streaming Server
```bash
# Linux/Mac
export STREAM_HOST=192.168.1.100
export STREAM_PORT=9000
python src/main.py

# Windows
set STREAM_HOST=192.168.1.100
set STREAM_PORT=9000
python src/main.py
```

### Example 3: Command Line Arguments
The main application also accepts command-line arguments:
```bash
python src/main.py --host 192.168.1.100 --port 9000 --output events.jsonl
```

### Example 4: Using .env File
Create a `.env` file in the project root:
```bash
# Production Configuration
STREAM_HOST=prod-server.example.com
STREAM_PORT=8765
DB_PATH=/var/data/sentinel/production.db
LOG_LEVEL=WARNING
LONG_QUEUE_THRESHOLD=8
TARGET_CUSTOMERS_PER_STATION=10
```

Install python-dotenv and load it in settings:
```bash
pip install python-dotenv
```

Run normally:
```bash
python src/main.py
```

## Default Values
All configuration options have sensible defaults based on the project requirements. If you don't set an environment variable, the default value will be used.

See `.env.example` for all default values.

## Best Practices

1. **Never commit .env files**: Add `.env` to your `.gitignore`
2. **Use .env.example as template**: Keep it updated with all available options
3. **Document custom configurations**: If you change defaults, document why
4. **Use absolute paths in production**: Relative paths work for development
5. **Validate configurations**: The system will use defaults if invalid values are provided

## Troubleshooting

### Database not found
- Check `DB_PATH` is correct
- Ensure the directory exists (the database file will be created automatically)
- Use absolute paths if relative paths cause issues

### Cannot connect to streaming server
- Verify `STREAM_HOST` and `STREAM_PORT` are correct
- Check network connectivity
- Ensure the streaming server is running

### Station configuration issues
- Ensure `SELF_CHECKOUT_STATIONS` is comma-separated without spaces
- Station IDs should match the streaming data format

## Migration from Hardcoded Values
All previously hardcoded values have been moved to environment variables with the same default values. Your existing code will continue to work without any changes, but you can now configure it externally.
