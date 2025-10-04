-- RFID Events Table
CREATE TABLE IF NOT EXISTS rfid_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    station_id TEXT NOT NULL,
    status TEXT,
    epc TEXT,
    sku TEXT,
    location TEXT
);

-- POS Transactions Table
CREATE TABLE IF NOT EXISTS pos_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    station_id TEXT NOT NULL,
    status TEXT,
    customer_id TEXT,
    sku TEXT,
    product_name TEXT,
    barcode TEXT,
    price REAL,
    weight_g REAL
);

-- Queue Events Table
CREATE TABLE IF NOT EXISTS queue_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    station_id TEXT NOT NULL,
    status TEXT,
    customer_count INTEGER,
    average_dwell_time REAL
);

-- Product Recognition Table
CREATE TABLE IF NOT EXISTS product_recognition (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    station_id TEXT NOT NULL,
    status TEXT,
    predicted_product TEXT,
    accuracy REAL
);

-- Detected Events Table
CREATE TABLE IF NOT EXISTS detected_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    event_name TEXT NOT NULL,
    event_data TEXT
);

-- Inventory Snapshots Table
CREATE TABLE IF NOT EXISTS inventory_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    sku TEXT NOT NULL,
    quantity INTEGER
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_rfid_timestamp ON rfid_events(timestamp);
CREATE INDEX IF NOT EXISTS idx_rfid_station ON rfid_events(station_id);
CREATE INDEX IF NOT EXISTS idx_pos_timestamp ON pos_transactions(timestamp);
CREATE INDEX IF NOT EXISTS idx_pos_station ON pos_transactions(station_id);
CREATE INDEX IF NOT EXISTS idx_queue_timestamp ON queue_events(timestamp);
CREATE INDEX IF NOT EXISTS idx_queue_station ON queue_events(station_id);