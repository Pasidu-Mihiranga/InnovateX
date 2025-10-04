# Project Sentinel - System Architecture

## Overview
Project Sentinel detects fraud and optimizes operations in retail self-checkout systems using real-time event processing.

---

## System Architecture┌─────────────────────────────────────────┐
│          Dashboard (Streamlit)          │
│        Visualize alerts & metrics       │
└─────────────────────────────────────────┘
▲
│
┌─────────────────────────────────────────┐
│        Detection Algorithms             │
│  • Scan Avoidance                       │
│  • Barcode Switching                    │
│  • Weight Discrepancy                   │
│  • Queue Analysis                       │
│  • Inventory Checking                   │
└─────────────────────────────────────────┘
▲
│
┌─────────────────────────────────────────┐
│       Data Processing Layer             │
│  • Clean & Validate                     │
│  • Correlate Events                     │
│  • Extract Features                     │
└─────────────────────────────────────────┘
▲
│
┌─────────────────────────────────────────┐
│        Data Ingestion Layer             │
│  • Stream Client (TCP)                  │
│  • Data Parser                          │
│  • Event Buffer (60s window)            │
└─────────────────────────────────────────┘
▲
│
┌─────────────────────────────────────────┐
│        Data Sources                     │
│  RFID | POS | Queue | Recognition       │
│     Streaming Server (Port 8765)        │
└─────────────────────────────────────────┘
▲
│
┌─────────────────────────────────────────┐
│        Storage Layer                    │
│  SQLite Database | JSONL Files          │
└─────────────────────────────────────────┘

---

## Components

### 1. Data Ingestion Layer
- **Stream Client**: TCP connection to streaming server
- **Data Parser**: Parse JSONL events by type
- **Data Buffer**: In-memory 60-second rolling window

### 2. Data Processing Layer
- **Data Cleaner**: Remove duplicates, validate ranges
- **Data Correlator**: Sync events across streams (10s window)
- **Feature Extractor**: Extract metrics for detection

### 3. Detection Algorithms
- **Scan Avoidance**: Compare RFID vs POS scans
- **Barcode Switching**: Detect price/weight mismatches
- **Weight Discrepancy**: Validate scale readings
- **Queue Analyzer**: Monitor queue lengths
- **Inventory Checker**: Track stock discrepancies
- **Optimizer**: Recommend staffing/station actions

### 4. Storage Layer
- **SQLite Database**: Transaction history, events
- **JSONL Files**: Event logs for submission

### 5. Presentation Layer
- **Streamlit Dashboard**: Real-time visualization

---

## Data Flow
Stream Server → TCP Events (Port 8765)
Stream Client → Parse & Buffer
Algorithms → Detect Issues
Event Writer → Save to JSONL
Dashboard → Display Alerts
Database → Store History


---

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.9+ |
| Data Processing | Pandas | 2.0+ |
| Numerical Computing | NumPy | 1.24+ |
| Database | SQLite | 3.x |
| Dashboard | Streamlit | 1.28+ |
| Visualization | Plotly | 5.17+ |

---

## File Structuresrc/
├── main.py                 # Entry point
├── config/                 # Configuration
├── algorithms/             # Detection algorithms
├── data_ingestion/         # Stream client & parser
├── data_processing/        # Data cleaning
├── event_generator/        # Event coordinator
├── database/               # SQLite manager
└── dashboard/              # Streamlit UIevidence/
├── output/                 # Generated events.jsonl
├── screenshots/            # Dashboard captures
└── executables/            # run_demo.py

---

## Performance

- **Throughput**: 100+ events/second
- **Latency**: < 100ms per event
- **Memory**: ~500MB typical
- **Storage**: ~1GB/month/store

---

## Deployment

### Development Mode
```bashTerminal 1: Streaming Server
cd data/streaming-server
python stream_server.py --port 8765 --speed 10 --loopTerminal 2: Detection System
python src/main.pyTerminal 3: Dashboard
streamlit run src/dashboard/app.py

### Production Mode
```bashcd evidence/executables
python run_demo.py

---

## Configuration

Edit `src/config/settings.py` for:
- Streaming server host/port
- Detection thresholds
- Database paths
- Logging levels

---

## Scalability

### Horizontal Scaling
- Multiple worker processes
- Message queue (RabbitMQ/Kafka)
- Load balancing

### Vertical Scaling
- Increase CPU/RAM
- Database optimization
- Caching (Redis)

---

## Security

- Input validation
- Database encryption
- Network TLS
- Rate limiting
- Access logging

---

## Monitoring

- Structured logging (JSON)
- Performance metrics
- Error tracking
- Health checks

---

## Future Enhancements

- Machine learning models
- Mobile app
- REST API
- Multi-store dashboard
- Predictive analytics