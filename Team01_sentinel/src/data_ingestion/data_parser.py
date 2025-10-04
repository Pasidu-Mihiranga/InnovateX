from typing import Dict, Any, Optional
from src.utils.logger import setup_logger
from src.utils.validators import *

logger = setup_logger(__name__)

class DataParser:
    """Parse and categorize incoming stream data"""
    
    @staticmethod
    def identify_dataset(event: Dict[str, Any]) -> Optional[str]:
        """Identify which dataset an event belongs to"""
        return event.get('dataset')
    
    @staticmethod
    def parse_rfid_event(event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse RFID reading event"""
        try:
            payload = event.get('event', {})
            if validate_rfid_data(payload):
                return {
                    'timestamp': payload['timestamp'],
                    'station_id': payload['station_id'],
                    'status': payload['status'],
                    'epc': payload['data']['epc'],
                    'sku': payload['data']['sku'],
                    'location': payload['data']['location']
                }
        except Exception as e:
            logger.error(f"Failed to parse RFID event: {e}")
        return None
    
    @staticmethod
    def parse_pos_event(event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse POS transaction event"""
        try:
            payload = event.get('event', {})
            if validate_pos_data(payload):
                return {
                    'timestamp': payload['timestamp'],
                    'station_id': payload['station_id'],
                    'status': payload['status'],
                    'customer_id': payload['data']['customer_id'],
                    'sku': payload['data']['sku'],
                    'product_name': payload['data']['product_name'],
                    'barcode': payload['data']['barcode'],
                    'price': payload['data']['price'],
                    'weight_g': payload['data']['weight_g']
                }
        except Exception as e:
            logger.error(f"Failed to parse POS event: {e}")
        return None
    
    @staticmethod
    def parse_queue_event(event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse queue monitoring event"""
        try:
            payload = event.get('event', {})
            if validate_queue_data(payload):
                return {
                    'timestamp': payload['timestamp'],
                    'station_id': payload['station_id'],
                    'status': payload['status'],
                    'customer_count': payload['data']['customer_count'],
                    'average_dwell_time': payload['data']['average_dwell_time']
                }
        except Exception as e:
            logger.error(f"Failed to parse queue event: {e}")
        return None
    
    @staticmethod
    def parse_product_recognition_event(event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse product recognition event"""
        try:
            payload = event.get('event', {})
            if validate_product_recognition_data(payload):
                return {
                    'timestamp': payload['timestamp'],
                    'station_id': payload['station_id'],
                    'status': payload['status'],
                    'predicted_product': payload['data']['predicted_product'],
                    'accuracy': payload['data']['accuracy']
                }
        except Exception as e:
            logger.error(f"Failed to parse product recognition event: {e}")
        return None
    
    @staticmethod
    def parse_inventory_event(event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse inventory snapshot event"""
        try:
            payload = event.get('event', {})
            if validate_inventory_data(payload):
                return {
                    'timestamp': payload['timestamp'],
                    'inventory': payload['data']
                }
        except Exception as e:
            logger.error(f"Failed to parse inventory event: {e}")
        return None