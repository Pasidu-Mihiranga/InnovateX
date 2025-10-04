"""
Test suite for Project Sentinel
This package contains unit tests for all components
"""

import sys
from pathlib import Path

# Add project root to Python path for imports
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

__version__ = "1.0.0"
__author__ = "Project Sentinel Team"

# Test configuration
TEST_DATA_DIR = PROJECT_ROOT / "data" / "input"
TEST_OUTPUT_DIR = PROJECT_ROOT / "tests" / "test_output"

# Create test output directory if it doesn't exist
TEST_OUTPUT_DIR.mkdir(exist_ok=True)

# Import test utilities
from .test_utils import (
    create_mock_rfid_event,
    create_mock_pos_event,
    create_mock_queue_event,
    create_mock_inventory_event
)

__all__ = [
    'create_mock_rfid_event',
    'create_mock_pos_event',
    'create_mock_queue_event',
    'create_mock_inventory_event',
    'TEST_DATA_DIR',
    'TEST_OUTPUT_DIR'
]