import json
from pathlib import Path
from typing import List, Dict, Any
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class EventWriter:
    """Write detected events to JSONL file"""
    
    @staticmethod
    def write_events(events: List[Dict[str, Any]], output_path: Path):
        """
        Write events to JSONL file
        
        Format:
        {"timestamp":"2025-08-13T16:00:00","event_id":"E001","event_data":{...}}
        """
        
        # Sort events by timestamp
        sorted_events = sorted(events, key=lambda x: x.get('timestamp', ''))
        
        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            for idx, event in enumerate(sorted_events):
                # Extract timestamp
                timestamp = event.pop('timestamp', '')
                
                # Format event
                formatted_event = {
                    'timestamp': timestamp,
                    'event_id': f"E{idx:03d}",
                    'event_data': event
                }
                
                # Write to file
                f.write(json.dumps(formatted_event) + '\n')
        
        logger.info(f"Wrote {len(sorted_events)} events to {output_path}")
    
    @staticmethod
    def append_event(event: Dict[str, Any], output_path: Path, event_id: str = None):
        """Append single event to file"""
        
        timestamp = event.pop('timestamp', '')
        
        formatted_event = {
            'timestamp': timestamp,
            'event_id': event_id or f"E{hash(str(event)) % 1000:03d}",
            'event_data': event
        }
        
        with open(output_path, 'a') as f:
            f.write(json.dumps(formatted_event) + '\n')