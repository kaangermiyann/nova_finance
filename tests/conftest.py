"""Shared pytest fixtures and configuration."""
import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta


@pytest.fixture
def sample_stock_data():
    """Create sample OHLCV stock data for testing."""
    dates = pd.date_range(start="2024-01-01", end="2024-01-10", freq="D")
    data = {
        "Open": [100.0 + i for i in range(len(dates))],
        "High": [105.0 + i for i in range(len(dates))],
        "Low": [95.0 + i for i in range(len(dates))],
        "Close": [102.0 + i for i in range(len(dates))],
        "Volume": [1000000 + i * 10000 for i in range(len(dates))],
    }
    return pd.DataFrame(data, index=dates)


@pytest.fixture
def sample_stock_data_with_nulls():
    """Create sample stock data with null values."""
    dates = pd.date_range(start="2024-01-01", end="2024-01-10", freq="D")
    data = {
        "Open": [100.0, np.nan, 102.0, 103.0, 104.0, 105.0, 106.0, 107.0, 108.0, 109.0],
        "High": [105.0 + i for i in range(len(dates))],
        "Low": [95.0 + i for i in range(len(dates))],
        "Close": [102.0 + i for i in range(len(dates))],
        "Volume": [1000000 + i * 10000 for i in range(len(dates))],
    }
    return pd.DataFrame(data, index=dates)


@pytest.fixture
def incomplete_stock_data():
    """Create stock data missing required columns."""
    dates = pd.date_range(start="2024-01-01", end="2024-01-05", freq="D")
    data = {
        "Open": [100.0 + i for i in range(len(dates))],
        "Close": [102.0 + i for i in range(len(dates))],
        # Missing: High, Low, Volume
    }
    return pd.DataFrame(data, index=dates)


@pytest.fixture
def date_range():
    """Create common date range for testing."""
    return {
        "start": "2024-01-01",
        "end": "2024-01-10",
        "start_dt": datetime(2024, 1, 1),
        "end_dt": datetime(2024, 1, 10),
    }


@pytest.fixture
def temp_data_dir(tmp_path):
    """Create temporary directory for data files."""
    data_dir = tmp_path / "data" / "raw"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


@pytest.fixture
def stock_symbols():
    """Common stock symbols for testing."""
    return {
        "valid": ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"],
        "invalid": ["INVALID123", "NOTASTOCK"],
        "mixed": ["AAPL", "INVALID123", "GOOGL"],
    }


@pytest.fixture
def sample_company_info():
    """Sample company information response."""
    return {
        "symbol": "AAPL",
        "longName": "Apple Inc.",
        "shortName": "Apple",
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "marketCap": 3000000000000,
        "currency": "USD",
        "exchange": "NASDAQ",
        "country": "United States",
    }
