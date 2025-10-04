from datetime import datetime
from typing import Dict, Any, List
import json

def parse_timestamp(timestamp_str: str) -> datetime:
    """Parse ISO format timestamp"""
    return datetime.fromisoformat(timestamp_str)

def format_timestamp(dt: datetime) -> str:
    """Format datetime to ISO string"""
    return dt.isoformat()

def calculate_time_diff(ts1: str, ts2: str) -> float:
    """Calculate time difference in seconds"""
    dt1 = parse_timestamp(ts1)
    dt2 = parse_timestamp(ts2)
    return abs((dt2 - dt1).total_seconds())

def load_jsonl(file_path: str) -> List[Dict[str, Any]]:
    """Load JSONL file"""
    data = []
    with open(file_path, 'r') as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    return data

def save_jsonl(data: List[Dict[str, Any]], file_path: str):
    """Save data to JSONL file"""
    with open(file_path, 'w') as f:
        for item in data:
            f.write(json.dumps(item) + '\n')

def extract_sku_from_epc(epc: str, products_df) -> str:
    """Extract SKU from EPC using product catalog"""
    # This is a placeholder - implement based on EPC range logic
    return None

def calculate_percentage_diff(value1: float, value2: float) -> float:
    """Calculate percentage difference"""
    if value1 == 0:
        return float('inf') if value2 != 0 else 0
    return abs(value1 - value2) / value1