import socket
import json
from typing import Iterator, Dict, Any
from src.utils.logger import setup_logger
from src.config.settings import STREAM_HOST, STREAM_PORT

logger = setup_logger(__name__, "stream_client.log")

class StreamClient:
    """Client to connect to streaming server and receive events"""
    
    def __init__(self, host: str = STREAM_HOST, port: int = STREAM_PORT):
        self.host = host
        self.port = port
        self.socket = None
        
    def connect(self):
        """Establish connection to streaming server"""
        try:
            self.socket = socket.create_connection((self.host, self.port))
            logger.info(f"Connected to streaming server at {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect: {e}")
            return False
    
    def read_events(self) -> Iterator[Dict[str, Any]]:
        """Read events from the stream"""
        if not self.socket:
            logger.error("Not connected to server")
            return
        
        try:
            with self.socket.makefile("r", encoding="utf-8") as stream:
                for line in stream:
                    if not line.strip():
                        continue
                    
                    try:
                        event = json.loads(line)
                        
                        # Skip banner
                        if 'service' in event:
                            logger.info(f"Received banner: {event.get('service')}")
                            continue
                        
                        yield event
                        
                    except json.JSONDecodeError as e:
                        logger.error(f"Failed to parse JSON: {e}")
                        continue
                        
        except Exception as e:
            logger.error(f"Error reading events: {e}")
        finally:
            self.close()
    
    def close(self):
        """Close connection"""
        if self.socket:
            self.socket.close()
            logger.info("Connection closed")