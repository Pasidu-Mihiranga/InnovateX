# Project Sentinel - System Architecture

## Overview

Project Sentinel is a real-time retail intelligence system designed to detect and prevent fraud, optimize operations, and improve customer experience in modern supermarkets with self-checkout stations.

## System Components

### 1. Data Ingestion Layer
**Purpose**: Connect to streaming data sources and receive real-time events

**Components**:
- `StreamClient`: TCP socket client for streaming server
- `DataParser`: Parse and categorize incoming events
- `DataBuffer`: In-memory buffer for recent events

**Data Sources**:
- RFID readings (product tracking)
- POS transactions (checkout events)
- Queue monitoring (customer flow)
- Product recognition (vision AI)
- Inventory snapshots (stock levels)

### 2. Data Processing Layer
**Purpose**: Clean, validate, and correlate data from multiple streams

**Components**:
- `DataCleaner`: Handle missing/corrupt data
- `DataCorrelator`: Synchronize and correlate events
- `FeatureExtractor`: Extract features for detection

**Key Operations**:
- Timestamp synchronization
- Cross-stream correlation
- Data validation
- Feature engineering

### 3. Detection Layer
**Purpose**: Identify security threats and operational issues

**Algorithms**:
1. **Scan Avoidance Detection**: RFID vs POS comparison
2. **Barcode Switching Detection**: Price/weight mismatch analysis
3. **Weight Discrepancy Detection**: Scale validation
4. **System Crash Detection**: Monitor system health
5. **Queue Analysis**: Track queue lengths
6. **Wait Time Analysis**: Monitor customer wait times
7. **Inventory Checking**: Track stock discrepancies
8. **Optimization Engine**: Staffing recommendations

### 4. Storage Layer
**Purpose**: Persist events and analytics

**Components**:
- SQLite database for event storage
- JSONL files for event export
- In-memory buffers for real-time processing

### 5. Visualization Layer
**Purpose**: Present insights through interactive dashboard

**Features**:
- Real-time alerts
- Queue monitoring
- Transaction analytics
- Inventory status
- KPI metrics

## Data Flow