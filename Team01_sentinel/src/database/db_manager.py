import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from src.utils.logger import setup_logger
from src.config.settings import DB_PATH

logger = setup_logger(__name__)

class DatabaseManager:
    """Manage SQLite database operations"""
    
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self.connection = None
        self.initialize_database()
    
    def initialize_database(self):
        """Initialize database with schema"""
        self.connection = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        
        cursor = self.connection.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rfid_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                station_id TEXT,
                status TEXT,
                epc TEXT,
                sku TEXT,
                location TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pos_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                station_id TEXT,
                status TEXT,
                customer_id TEXT,
                sku TEXT,
                product_name TEXT,
                barcode TEXT,
                price REAL,
                weight_g REAL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS queue_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                station_id TEXT,
                status TEXT,
                customer_count INTEGER,
                average_dwell_time REAL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS product_recognition (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                station_id TEXT,
                status TEXT,
                predicted_product TEXT,
                accuracy REAL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detected_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                event_name TEXT,
                event_data TEXT
            )
        ''')
        
        self.connection.commit()
        logger.info(f"Database initialized at {self.db_path}")
    
    def insert_rfid_event(self, event: Dict[str, Any]):
        """Insert RFID event"""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO rfid_events (timestamp, station_id, status, epc, sku, location)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            event['timestamp'],
            event['station_id'],
            event['status'],
            event['epc'],
            event['sku'],
            event['location']
        ))
        self.connection.commit()
    
    def insert_pos_transaction(self, event: Dict[str, Any]):
        """Insert POS transaction"""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO pos_transactions (timestamp, station_id, status, customer_id, 
                                         sku, product_name, barcode, price, weight_g)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            event['timestamp'],
            event['station_id'],
            event['status'],
            event['customer_id'],
            event['sku'],
            event['product_name'],
            event['barcode'],
            event['price'],
            event['weight_g']
        ))
        self.connection.commit()
    
    def insert_queue_event(self, event: Dict[str, Any]):
        """Insert queue event"""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO queue_events (timestamp, station_id, status, customer_count, average_dwell_time)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            event['timestamp'],
            event['station_id'],
            event['status'],
            event['customer_count'],
            event['average_dwell_time']
        ))
        self.connection.commit()
    
    def query_recent_events(self, table: str, station_id: str = None, limit: int = 100) -> List[Dict]:
        """Query recent events"""
        cursor = self.connection.cursor()
        
        if station_id:
            cursor.execute(f'''
                SELECT * FROM {table} 
                WHERE station_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (station_id, limit))
        else:
            cursor.execute(f'''
                SELECT * FROM {table} 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")