from typing import Dict, Any, List
from datetime import datetime

def validate_timestamp(timestamp: str) -> bool:
    """Validate timestamp format"""
    try:
        datetime.fromisoformat(timestamp)
        return True
    except (ValueError, TypeError):
        return False

def validate_station_id(station_id: str) -> bool:
    """Validate station ID"""
    from src.config.settings import ALL_STATIONS
    return station_id in ALL_STATIONS

def validate_sku(sku: str) -> bool:
    """Validate SKU format"""
    return isinstance(sku, str) and len(sku) > 0

def validate_rfid_data(data: Dict[str, Any]) -> bool:
    """Validate RFID data structure"""
    required_fields = ['timestamp', 'station_id', 'status', 'data']
    if not all(field in data for field in required_fields):
        return False
    
    data_fields = ['epc', 'sku', 'location']
    return all(field in data['data'] for field in data_fields)

def validate_pos_data(data: Dict[str, Any]) -> bool:
    """Validate POS transaction data"""
    required_fields = ['timestamp', 'station_id', 'status', 'data']
    if not all(field in data for field in required_fields):
        return False
    
    data_fields = ['customer_id', 'sku', 'barcode', 'price', 'weight_g']
    return all(field in data['data'] for field in data_fields)

def validate_queue_data(data: Dict[str, Any]) -> bool:
    """Validate queue monitoring data"""
    required_fields = ['timestamp', 'station_id', 'status', 'data']
    if not all(field in data for field in required_fields):
        return False
    
    data_fields = ['customer_count', 'average_dwell_time']
    return all(field in data['data'] for field in data_fields)

def validate_product_recognition_data(data: Dict[str, Any]) -> bool:
    """Validate product recognition data"""
    required_fields = ['timestamp', 'station_id', 'status', 'data']
    if not all(field in data for field in required_fields):
        return False
    
    data_fields = ['predicted_product', 'accuracy']
    return all(field in data['data'] for field in data_fields)

def validate_inventory_data(data: Dict[str, Any]) -> bool:
    """Validate inventory snapshot data"""
    return 'timestamp' in data and 'data' in data and isinstance(data['data'], dict)