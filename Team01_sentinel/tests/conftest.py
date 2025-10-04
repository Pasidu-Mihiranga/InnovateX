"""
Pytest configuration and shared fixtures
"""

import pytest
import pandas as pd
from pathlib import Path
import sys

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from tests.test_utils import (
    create_mock_products_dataframe,
    create_mock_customers_dataframe,
    MockDatabase,
    cleanup_test_outputs
)


@pytest.fixture(scope="session")
def products_df():
    """Fixture for products DataFrame"""
    return create_mock_products_dataframe()


@pytest.fixture(scope="session")
def customers_df():
    """Fixture for customers DataFrame"""
    return create_mock_customers_dataframe()


@pytest.fixture(scope="function")
def mock_db():
    """Fixture for mock database"""
    db = MockDatabase()
    yield db
    db.clear()


@pytest.fixture(scope="function")
def clean_test_output():
    """Fixture to clean test outputs before and after tests"""
    cleanup_test_outputs()
    yield
    cleanup_test_outputs()


@pytest.fixture(scope="session")
def test_data_dir():
    """Fixture for test data directory"""
    return PROJECT_ROOT / "data" / "input"


@pytest.fixture(scope="session")
def test_output_dir():
    """Fixture for test output directory"""
    output_dir = PROJECT_ROOT / "tests" / "test_output"
    output_dir.mkdir(exist_ok=True)
    return output_dir


# Configuration for pytest
def pytest_configure(config):
    """Configure pytest"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )