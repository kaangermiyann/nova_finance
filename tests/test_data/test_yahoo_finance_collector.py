"""Tests for Yahoo Finance data collector."""
import pytest
import pandas as pd
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from src.data.collectors.yahoo_finance import YahooFinanceCollector


@pytest.fixture
def collector(tmp_path):
    """Create a YahooFinanceCollector with temporary directory."""
    return YahooFinanceCollector(data_dir=tmp_path)


@pytest.fixture
def sample_stock_data():
    """Create sample stock data DataFrame."""
    dates = pd.date_range(start="2024-01-01", end="2024-01-10", freq="D")
    data = {
        "Open": [100.0 + i for i in range(len(dates))],
        "High": [105.0 + i for i in range(len(dates))],
        "Low": [95.0 + i for i in range(len(dates))],
        "Close": [102.0 + i for i in range(len(dates))],
        "Volume": [1000000 + i * 10000 for i in range(len(dates))],
    }
    return pd.DataFrame(data, index=dates)


class TestYahooFinanceCollector:
    """Test suite for YahooFinanceCollector."""

    def test_initialization(self, tmp_path):
        """Test collector initialization."""
        collector = YahooFinanceCollector(data_dir=tmp_path)
        assert collector.data_dir == tmp_path
        assert collector.data_dir.exists()

    def test_initialization_default_dir(self):
        """Test collector initialization with default directory."""
        collector = YahooFinanceCollector()
        assert collector.data_dir is not None
        assert "data/raw" in str(collector.data_dir)

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_download_stock_data_success(self, mock_ticker, collector, sample_stock_data):
        """Test successful download of stock data."""
        # Setup mock
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        # Download data
        result = collector.download_stock_data("AAPL", "2024-01-01", "2024-01-10")

        # Assertions
        assert result is not None
        assert len(result) == len(sample_stock_data)
        assert "Symbol" in result.columns
        assert (result["Symbol"] == "AAPL").all()
        mock_ticker.assert_called_once_with("AAPL")
        mock_ticker_instance.history.assert_called_once()

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_download_stock_data_empty_response(self, mock_ticker, collector):
        """Test handling of empty data response."""
        # Setup mock
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = pd.DataFrame()
        mock_ticker.return_value = mock_ticker_instance

        # Download data
        result = collector.download_stock_data("INVALID", "2024-01-01", "2024-01-10")

        # Assertions
        assert result is None

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_download_stock_data_exception(self, mock_ticker, collector):
        """Test handling of exceptions during download."""
        # Setup mock to raise exception
        mock_ticker.side_effect = Exception("API Error")

        # Download data
        result = collector.download_stock_data("AAPL", "2024-01-01", "2024-01-10")

        # Assertions
        assert result is None

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_download_stock_data_missing_columns(self, mock_ticker, collector):
        """Test handling of data with missing required columns."""
        # Setup mock with incomplete data
        incomplete_data = pd.DataFrame({"Open": [100], "Close": [102]})
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = incomplete_data
        mock_ticker.return_value = mock_ticker_instance

        # Download data
        result = collector.download_stock_data("AAPL", "2024-01-01", "2024-01-10")

        # Assertions
        assert result is None

    @patch.object(YahooFinanceCollector, "download_stock_data")
    def test_download_multiple_stocks_success(self, mock_download, collector, sample_stock_data):
        """Test downloading multiple stocks."""
        # Setup mock
        def side_effect(symbol, start, end):
            df = sample_stock_data.copy()
            df["Symbol"] = symbol
            return df

        mock_download.side_effect = side_effect

        # Download multiple stocks
        symbols = ["AAPL", "GOOGL", "MSFT"]
        results = collector.download_multiple_stocks(symbols, "2024-01-01", "2024-01-10")

        # Assertions
        assert len(results) == 3
        assert all(symbol in results for symbol in symbols)
        assert mock_download.call_count == 3

    @patch.object(YahooFinanceCollector, "download_stock_data")
    def test_download_multiple_stocks_partial_failure(self, mock_download, collector, sample_stock_data):
        """Test downloading multiple stocks with some failures."""
        # Setup mock - one succeeds, one fails
        def side_effect(symbol, start, end):
            if symbol == "AAPL":
                df = sample_stock_data.copy()
                df["Symbol"] = symbol
                return df
            return None

        mock_download.side_effect = side_effect

        # Download multiple stocks
        symbols = ["AAPL", "INVALID"]
        results = collector.download_multiple_stocks(symbols, "2024-01-01", "2024-01-10")

        # Assertions
        assert len(results) == 1
        assert "AAPL" in results
        assert "INVALID" not in results

    @patch.object(YahooFinanceCollector, "download_multiple_stocks")
    def test_download_and_save_single_symbol(self, mock_download, collector, sample_stock_data):
        """Test download_and_save with single symbol."""
        # Setup mock
        df = sample_stock_data.copy()
        df["Symbol"] = "AAPL"
        mock_download.return_value = {"AAPL": df}

        # Download and save
        collector.download_and_save("AAPL", "2024-01-01", "2024-01-10")

        # Assertions
        saved_files = list(collector.data_dir.glob("*.csv"))
        assert len(saved_files) == 1
        assert "AAPL" in saved_files[0].name

        # Verify saved data
        saved_df = pd.read_csv(saved_files[0])
        assert len(saved_df) == len(df)

    @patch.object(YahooFinanceCollector, "download_multiple_stocks")
    def test_download_and_save_multiple_symbols(self, mock_download, collector, sample_stock_data):
        """Test download_and_save with multiple symbols."""
        # Setup mock
        df1 = sample_stock_data.copy()
        df1["Symbol"] = "AAPL"
        df2 = sample_stock_data.copy()
        df2["Symbol"] = "GOOGL"
        mock_download.return_value = {"AAPL": df1, "GOOGL": df2}

        # Download and save
        symbols = ["AAPL", "GOOGL"]
        collector.download_and_save(symbols, "2024-01-01", "2024-01-10")

        # Assertions
        saved_files = list(collector.data_dir.glob("*.csv"))
        assert len(saved_files) == 1

        # Verify saved data
        saved_df = pd.read_csv(saved_files[0])
        assert len(saved_df) == len(df1) + len(df2)

    @patch.object(YahooFinanceCollector, "download_multiple_stocks")
    def test_download_and_save_custom_filename(self, mock_download, collector, sample_stock_data):
        """Test download_and_save with custom filename."""
        # Setup mock
        df = sample_stock_data.copy()
        df["Symbol"] = "AAPL"
        mock_download.return_value = {"AAPL": df}

        # Download and save
        custom_filename = "my_custom_data.csv"
        collector.download_and_save("AAPL", "2024-01-01", "2024-01-10", filename=custom_filename)

        # Assertions
        saved_file = collector.data_dir / custom_filename
        assert saved_file.exists()

    @patch.object(YahooFinanceCollector, "download_multiple_stocks")
    def test_download_and_save_no_data(self, mock_download, collector):
        """Test download_and_save raises error when no data downloaded."""
        # Setup mock - no data
        mock_download.return_value = {}

        # Download and save should raise ValueError
        with pytest.raises(ValueError, match="No data was downloaded"):
            collector.download_and_save("INVALID", "2024-01-01", "2024-01-10")

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_get_stock_info_success(self, mock_ticker, collector):
        """Test successful retrieval of stock info."""
        # Setup mock
        mock_info = {
            "symbol": "AAPL",
            "longName": "Apple Inc.",
            "sector": "Technology",
            "industry": "Consumer Electronics",
            "marketCap": 3000000000000,
        }
        mock_ticker_instance = Mock()
        mock_ticker_instance.info = mock_info
        mock_ticker.return_value = mock_ticker_instance

        # Get stock info
        result = collector.get_stock_info("AAPL")

        # Assertions
        assert result is not None
        assert result["symbol"] == "AAPL"
        assert result["longName"] == "Apple Inc."
        assert result["sector"] == "Technology"

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_get_stock_info_empty_response(self, mock_ticker, collector):
        """Test handling of empty info response."""
        # Setup mock
        mock_ticker_instance = Mock()
        mock_ticker_instance.info = {}
        mock_ticker.return_value = mock_ticker_instance

        # Get stock info
        result = collector.get_stock_info("INVALID")

        # Assertions
        assert result is None

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_get_stock_info_exception(self, mock_ticker, collector):
        """Test handling of exceptions during info retrieval."""
        # Setup mock to raise exception
        mock_ticker.side_effect = Exception("API Error")

        # Get stock info
        result = collector.get_stock_info("AAPL")

        # Assertions
        assert result is None
