# Project Sentinel - Quick Start Guide

## Prerequisites
- Python 3.8 or higher
- Windows/Linux/Mac

## Step-by-Step Instructions

### Option 1: Automated Demo (Easiest)

```bash
# 1. Navigate to the project directory
cd C:\Users\PASINDU\Desktop\inn\Team01_sentinel

# 2. Activate virtual environment (if you have one)
venv\Scripts\activate        # Windows
# OR
source venv/bin/activate     # Linux/Mac

# 3. Run the automated demo
cd evidence\executables
python run_demo.py
```

This will automatically:
- Install dependencies
- Start the streaming server
- Run the detection system
- Generate results in `./results/` folder
- Start the dashboard at http://localhost:8501

---

### Option 2: Manual Setup (Step by Step)

#### Step 1: Install Dependencies
```bash
cd C:\Users\PASINDU\Desktop\inn\Team01_sentinel

# Activate virtual environment (if exists)
venv\Scripts\activate        # Windows
# OR
source venv/bin/activate     # Linux/Mac

# Install required packages
pip install -r requirements.txt
```

#### Step 2: Configure Environment (Optional)
```bash
# Copy the example configuration
copy .env.example .env       # Windows
# OR
cp .env.example .env         # Linux/Mac

# Edit .env file with your settings (optional)
notepad .env                 # Windows
# OR
nano .env                    # Linux/Mac
```

**Note:** If you don't create a `.env` file, the system will use default values.

#### Step 3: Start Streaming Server
Open a **NEW terminal/command prompt**:

```bash
cd C:\Users\PASINDU\Desktop\inn\Team01_sentinel

# Activate virtual environment
venv\Scripts\activate        # Windows

# Start streaming server
cd data\streaming-server
python stream_server.py --port 8765 --speed 10 --loop
```

**Keep this terminal running!**

Server options:
- `--port 8765`: Server port (default)
- `--speed 10`: Events per second
- `--loop`: Restart streaming when data ends

#### Step 4: Run Main System
Open **ANOTHER NEW terminal/command prompt**:

```bash
cd C:\Users\PASINDU\Desktop\inn\Team01_sentinel

# Activate virtual environment
venv\Scripts\activate        # Windows

# Run the main detection system
python src\main.py
```

**Keep this terminal running!** You'll see:
- Connection status
- Events being processed
- Detection statistics

To stop: Press `Ctrl+C`

#### Step 5: View Dashboard (Optional)
Open **ANOTHER NEW terminal/command prompt**:

```bash
cd C:\Users\PASINDU\Desktop\inn\Team01_sentinel

# Activate virtual environment
venv\Scripts\activate        # Windows

# Start the dashboard
streamlit run src\dashboard\app.py
```

The dashboard will open automatically in your browser at:
**http://localhost:8501**

---

## Running with Custom Configuration

### Example 1: Different Database Location
```bash
# Windows
set DB_PATH=D:\sentinel_data\store.db
python src\main.py

# Linux/Mac
export DB_PATH=/mnt/data/sentinel/store.db
python src/main.py
```

### Example 2: Different Streaming Server
```bash
# Windows
set STREAM_HOST=192.168.1.100
set STREAM_PORT=9000
python src\main.py

# Linux/Mac
export STREAM_HOST=192.168.1.100
export STREAM_PORT=9000
python src/main.py
```

### Example 3: Using Command-Line Arguments
```bash
python src\main.py --host 127.0.0.1 --port 8765 --output events.jsonl
```

Available arguments:
- `--products`: Path to products CSV file
- `--customers`: Path to customers CSV file
- `--output`: Path to output events.jsonl file
- `--host`: Streaming server host
- `--port`: Streaming server port

---

## Verifying It's Working

### Check the Main System
You should see output like:
```
[INFO] Connecting to streaming server...
[INFO] Connected! Starting event processing...
[INFO] Processed 100 events | Rate: 12.5 events/s | Detected: 5
[INFO] Processed 200 events | Rate: 13.2 events/s | Detected: 12
```

### Check the Dashboard
1. Open http://localhost:8501 in your browser
2. You should see:
   - Real-time metrics
   - Transaction counts
   - Queue status
   - Alerts and events

### Check the Database
The database file `store_data.db` should be created in the project root. You can verify:
```bash
# Windows
dir store_data.db

# Linux/Mac
ls -lh store_data.db
```

### Check Output Files
Events are written to:
- `evidence\output\test\events.jsonl`
- Or your custom output path

---

## Troubleshooting

### Problem: "ModuleNotFoundError"
**Solution:** Install dependencies
```bash
pip install -r requirements.txt
```

### Problem: "Cannot connect to streaming server"
**Solution:**
1. Make sure the streaming server is running in a separate terminal
2. Check if port 8765 is already in use
3. Try a different port:
   ```bash
   # Terminal 1 (Server)
   python stream_server.py --port 9000

   # Terminal 2 (Main system)
   python src\main.py --port 9000
   ```

### Problem: "Database is locked"
**Solution:**
1. Close all programs accessing the database
2. Delete `store_data.db` and restart
3. Use a different database path:
   ```bash
   set DB_PATH=store_data_new.db
   python src\main.py
   ```

### Problem: "Dashboard shows no data"
**Solution:**
1. Make sure the main system is running
2. Refresh the dashboard (click refresh button)
3. Enable auto-refresh in the sidebar

### Problem: Data files not found
**Solution:**
Ensure these files exist:
- `data\input\products_list.csv`
- `data\input\customer_data.csv`

---

## Stopping the System

1. **Stop Main System:** Press `Ctrl+C` in the main system terminal
2. **Stop Streaming Server:** Press `Ctrl+C` in the server terminal
3. **Stop Dashboard:** Press `Ctrl+C` in the dashboard terminal

---

## Output Files

After running, you'll find:
- **Database:** `store_data.db` (all events stored here)
- **Events:** `evidence/output/test/events.jsonl` (detected events)
- **Logs:** `logs/*.log` (system logs)

---

## Next Steps

- Read `CONFIG_README.md` for advanced configuration options
- Check `evidence/output/test/events.jsonl` for detected events
- Explore the dashboard for real-time analytics
- Adjust detection thresholds in `.env` file

---

## Quick Reference

| Task | Command |
|------|---------|
| Install deps | `pip install -r requirements.txt` |
| Start server | `python data/streaming-server/stream_server.py --port 8765 --loop` |
| Run system | `python src/main.py` |
| Run dashboard | `streamlit run src/dashboard/app.py` |
| Auto demo | `python evidence/executables/run_demo.py` |

---

## Need Help?

Check the configuration guide: `CONFIG_README.md`
