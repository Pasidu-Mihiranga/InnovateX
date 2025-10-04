from typing import Dict, Any, Optional
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class DataCleaner:
    """Handle missing, corrupt, or delayed data"""
    
    @staticmethod
    def clean_event(event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Clean and validate event data"""
        if not event:
            return None
        
        # Check for required fields
        if 'timestamp' not in event:
            logger.warning("Event missing timestamp, skipping")
            return None
        
        # Handle missing optional fields
        cleaned = event.copy()
        
        # Set default status if missing
        if 'status' not in cleaned:
            cleaned['status'] = 'Unknown'
        
        return cleaned
    
    @staticmethod
    def handle_system_error(event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle system error status"""
        if event.get('status') in ['Read Error', 'System Crash']:
            logger.warning(f"System error detected: {event.get('status')} at {event.get('station_id')}")
        return event
    
    @staticmethod
    def fill_missing_values(event: Dict[str, Any], defaults: Dict[str, Any]) -> Dict[str, Any]:
        """Fill missing values with defaults"""
        for key, default_value in defaults.items():
            if key not in event or event[key] is None:
                event[key] = default_value
        return event
    
    @staticmethod
    def remove_duplicates(events: list) -> list:
        """Remove duplicate events based on timestamp and station"""
        seen = set()
        unique_events = []
        
        for event in events:
            key = (event.get('timestamp'), event.get('station_id'))
            if key not in seen:
                seen.add(key)
                unique_events.append(event)
        
        return unique_events
    
    @staticmethod
    def validate_numeric_ranges(event: Dict[str, Any]) -> bool:
        """Validate numeric values are in acceptable ranges"""
        # Check weight
        if 'weight_g' in event:
            if event['weight_g'] < 0 or event['weight_g'] > 50000:  # Max 50kg
                logger.warning(f"Invalid weight: {event['weight_g']}")
                return False
        
        # Check price
        if 'price' in event:
            if event['price'] < 0 or event['price'] > 1000000:  # Max 1M
                logger.warning(f"Invalid price: {event['price']}")
                return False
        
        # Check accuracy
        if 'accuracy' in event:
            if event['accuracy'] < 0 or event['accuracy'] > 1:
                logger.warning(f"Invalid accuracy: {event['accuracy']}")
                return False
        
        return True