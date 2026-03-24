"""Shared test fixtures for feature engineering tests."""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


@pytest.fixture
def sample_stock_data():
    """Create sample stock data for testing technical indicators.

    Returns 100 days of synthetic stock data with realistic OHLCV values.
    """
    np.random.seed(42)
    dates = pd.date_range(start="2024-01-01", periods=100, freq="D")

    # Generate realistic price data with trend and volatility
    base_price = 100
    trend = np.linspace(0, 20, 100)  # Upward trend
    noise = np.random.randn(100) * 2  # Random volatility
    close_prices = base_price + trend + noise

    # Generate OHLC from close prices
    data = {
        "Open": close_prices * (1 + np.random.randn(100) * 0.01),
        "High": close_prices * (1 + np.abs(np.random.randn(100)) * 0.015),
        "Low": close_prices * (1 - np.abs(np.random.randn(100)) * 0.015),
        "Close": close_prices,
        "Volume": np.random.randint(1000000, 5000000, 100)
    }

    df = pd.DataFrame(data, index=dates)

    # Ensure OHLC relationships are valid
    df["High"] = df[["Open", "High", "Close"]].max(axis=1)
    df["Low"] = df[["Open", "Low", "Close"]].min(axis=1)

    return df


@pytest.fixture
def sample_stock_data_trending_up():
    """Create sample stock data with strong upward trend."""
    np.random.seed(42)
    dates = pd.date_range(start="2024-01-01", periods=100, freq="D")

    base_price = 100
    trend = np.linspace(0, 50, 100)  # Strong upward trend
    noise = np.random.randn(100) * 1  # Low volatility
    close_prices = base_price + trend + noise

    data = {
        "Open": close_prices * (1 + np.random.randn(100) * 0.005),
        "High": close_prices * (1 + np.abs(np.random.randn(100)) * 0.01),
        "Low": close_prices * (1 - np.abs(np.random.randn(100)) * 0.01),
        "Close": close_prices,
        "Volume": np.random.randint(1000000, 5000000, 100)
    }

    df = pd.DataFrame(data, index=dates)
    df["High"] = df[["Open", "High", "Close"]].max(axis=1)
    df["Low"] = df[["Open", "Low", "Close"]].min(axis=1)

    return df


@pytest.fixture
def sample_stock_data_trending_down():
    """Create sample stock data with strong downward trend."""
    np.random.seed(42)
    dates = pd.date_range(start="2024-01-01", periods=100, freq="D")

    base_price = 150
    trend = np.linspace(0, -50, 100)  # Strong downward trend
    noise = np.random.randn(100) * 1  # Low volatility
    close_prices = base_price + trend + noise

    data = {
        "Open": close_prices * (1 + np.random.randn(100) * 0.005),
        "High": close_prices * (1 + np.abs(np.random.randn(100)) * 0.01),
        "Low": close_prices * (1 - np.abs(np.random.randn(100)) * 0.01),
        "Close": close_prices,
        "Volume": np.random.randint(1000000, 5000000, 100)
    }

    df = pd.DataFrame(data, index=dates)
    df["High"] = df[["Open", "High", "Close"]].max(axis=1)
    df["Low"] = df[["Open", "Low", "Close"]].min(axis=1)

    return df


@pytest.fixture
def sample_stock_data_volatile():
    """Create sample stock data with high volatility."""
    np.random.seed(42)
    dates = pd.date_range(start="2024-01-01", periods=100, freq="D")

    base_price = 100
    noise = np.random.randn(100) * 10  # High volatility
    close_prices = base_price + noise

    data = {
        "Open": close_prices * (1 + np.random.randn(100) * 0.05),
        "High": close_prices * (1 + np.abs(np.random.randn(100)) * 0.08),
        "Low": close_prices * (1 - np.abs(np.random.randn(100)) * 0.08),
        "Close": close_prices,
        "Volume": np.random.randint(500000, 10000000, 100)
    }

    df = pd.DataFrame(data, index=dates)
    df["High"] = df[["Open", "High", "Close"]].max(axis=1)
    df["Low"] = df[["Open", "Low", "Close"]].min(axis=1)

    return df


@pytest.fixture
def sample_stock_data_with_nulls():
    """Create sample stock data with some null values."""
    np.random.seed(42)
    dates = pd.date_range(start="2024-01-01", periods=100, freq="D")

    close_prices = 100 + np.random.randn(100) * 5

    data = {
        "Open": close_prices * (1 + np.random.randn(100) * 0.01),
        "High": close_prices * (1 + np.abs(np.random.randn(100)) * 0.015),
        "Low": close_prices * (1 - np.abs(np.random.randn(100)) * 0.015),
        "Close": close_prices,
        "Volume": np.random.randint(1000000, 5000000, 100)
    }

    df = pd.DataFrame(data, index=dates)
    df["High"] = df[["Open", "High", "Close"]].max(axis=1)
    df["Low"] = df[["Open", "Low", "Close"]].min(axis=1)

    # Introduce some null values
    df.loc[df.index[10:15], "Close"] = np.nan
    df.loc[df.index[30], "Volume"] = np.nan

    return df


@pytest.fixture
def minimal_stock_data():
    """Create minimal stock data (just enough for basic calculations)."""
    dates = pd.date_range(start="2024-01-01", periods=30, freq="D")

    data = {
        "Open": [100.0 + i * 0.5 for i in range(30)],
        "High": [102.0 + i * 0.5 for i in range(30)],
        "Low": [98.0 + i * 0.5 for i in range(30)],
        "Close": [101.0 + i * 0.5 for i in range(30)],
        "Volume": [1000000] * 30
    }

    return pd.DataFrame(data, index=dates)
