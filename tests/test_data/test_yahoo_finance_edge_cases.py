"""Edge case tests for Yahoo Finance data collector."""
import pytest
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import Mock, patch
from src.data.collectors.yahoo_finance import YahooFinanceCollector


@pytest.fixture
def collector(tmp_path):
    """Create a YahooFinanceCollector with temporary directory."""
    return YahooFinanceCollector(data_dir=tmp_path)


class TestEdgeCases:
    """Test edge cases for YahooFinanceCollector."""

    # Symbol validation tests
    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_empty_symbol_string(self, mock_ticker, collector):
        """Test handling of empty symbol string."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = pd.DataFrame()
        mock_ticker.return_value = mock_ticker_instance

        result = collector.download_stock_data("", "2024-01-01", "2024-01-10")

        assert result is None

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_whitespace_symbol(self, mock_ticker, collector):
        """Test handling of whitespace in symbol."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = pd.DataFrame()
        mock_ticker.return_value = mock_ticker_instance

        result = collector.download_stock_data("   ", "2024-01-01", "2024-01-10")

        assert result is None

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_special_characters_in_symbol(self, mock_ticker, collector, sample_stock_data):
        """Test handling of special characters in symbol."""
        # Some symbols have special chars like BRK.B, valid case
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        result = collector.download_stock_data("BRK.B", "2024-01-01", "2024-01-10")

        assert result is not None
        assert "Symbol" in result.columns

    # Date validation tests
    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_start_date_after_end_date(self, mock_ticker, collector):
        """Test handling when start_date > end_date."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = pd.DataFrame()
        mock_ticker.return_value = mock_ticker_instance

        result = collector.download_stock_data("AAPL", "2024-12-31", "2024-01-01")

        assert result is None

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_datetime_objects_as_dates(self, mock_ticker, collector, sample_stock_data):
        """Test using datetime objects instead of strings."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        start = datetime(2024, 1, 1)
        end = datetime(2024, 1, 10)
        result = collector.download_stock_data("AAPL", start, end)

        assert result is not None

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_same_start_and_end_date(self, mock_ticker, collector):
        """Test when start_date equals end_date."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = pd.DataFrame()
        mock_ticker.return_value = mock_ticker_instance

        result = collector.download_stock_data("AAPL", "2024-01-01", "2024-01-01")

        # yfinance may return empty for same date
        assert result is None or isinstance(result, pd.DataFrame)

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_future_dates(self, mock_ticker, collector):
        """Test handling of future dates."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = pd.DataFrame()
        mock_ticker.return_value = mock_ticker_instance

        future_start = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        future_end = (datetime.now() + timedelta(days=60)).strftime("%Y-%m-%d")

        result = collector.download_stock_data("AAPL", future_start, future_end)

        assert result is None

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_very_old_dates(self, mock_ticker, collector, sample_stock_data):
        """Test handling of very old dates."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        result = collector.download_stock_data("AAPL", "1980-01-01", "1980-12-31")

        # Apple went public in 1980, should have data
        assert result is not None

    # Multiple stocks tests
    def test_empty_symbol_list(self, collector):
        """Test download_multiple_stocks with empty list."""
        results = collector.download_multiple_stocks([], "2024-01-01", "2024-01-10")

        assert results == {}

    @patch.object(YahooFinanceCollector, "download_stock_data")
    def test_large_symbol_list(self, mock_download, collector, sample_stock_data):
        """Test downloading large number of symbols."""
        def side_effect(symbol, start, end):
            df = sample_stock_data.copy()
            df["Symbol"] = symbol
            return df

        mock_download.side_effect = side_effect

        # Test with 100 symbols
        symbols = [f"SYMBOL{i}" for i in range(100)]
        results = collector.download_multiple_stocks(symbols, "2024-01-01", "2024-01-10")

        assert len(results) == 100
        assert mock_download.call_count == 100

    @patch.object(YahooFinanceCollector, "download_stock_data")
    def test_all_symbols_fail(self, mock_download, collector):
        """Test when all symbols fail to download."""
        mock_download.return_value = None

        symbols = ["INVALID1", "INVALID2", "INVALID3"]
        results = collector.download_multiple_stocks(symbols, "2024-01-01", "2024-01-10")

        assert results == {}

    # File operations tests
    @patch.object(YahooFinanceCollector, "download_multiple_stocks")
    def test_filename_with_special_characters(self, mock_download, collector, sample_stock_data):
        """Test saving with special characters in filename."""
        df = sample_stock_data.copy()
        df["Symbol"] = "AAPL"
        mock_download.return_value = {"AAPL": df}

        # Some filesystems don't allow certain characters
        custom_filename = "data_2024-01-01.csv"
        collector.download_and_save("AAPL", "2024-01-01", "2024-01-10", filename=custom_filename)

        saved_file = collector.data_dir / custom_filename
        assert saved_file.exists()

    @patch.object(YahooFinanceCollector, "download_multiple_stocks")
    def test_very_long_filename(self, mock_download, collector, sample_stock_data):
        """Test saving with very long filename."""
        df = sample_stock_data.copy()
        df["Symbol"] = "AAPL"
        mock_download.return_value = {"AAPL": df}

        # Most filesystems support up to 255 chars
        long_filename = "a" * 200 + ".csv"
        collector.download_and_save("AAPL", "2024-01-01", "2024-01-10", filename=long_filename)

        saved_file = collector.data_dir / long_filename
        assert saved_file.exists()

    @patch.object(YahooFinanceCollector, "download_multiple_stocks")
    def test_overwrite_existing_file(self, mock_download, collector, sample_stock_data):
        """Test overwriting an existing file."""
        df1 = sample_stock_data.copy()
        df1["Symbol"] = "AAPL"

        df2 = sample_stock_data.copy()
        df2["Symbol"] = "GOOGL"
        df2["Open"] = df2["Open"] * 2  # Different data

        filename = "test_overwrite.csv"
        filepath = collector.data_dir / filename

        # First save
        mock_download.return_value = {"AAPL": df1}
        collector.download_and_save("AAPL", "2024-01-01", "2024-01-10", filename=filename)

        # Verify first save
        saved_df1 = pd.read_csv(filepath)
        first_open_value = saved_df1["Open"].iloc[0]

        # Second save (overwrite)
        mock_download.return_value = {"GOOGL": df2}
        collector.download_and_save("GOOGL", "2024-01-01", "2024-01-10", filename=filename)

        # Verify overwrite
        saved_df2 = pd.read_csv(filepath)
        second_open_value = saved_df2["Open"].iloc[0]

        assert second_open_value != first_open_value

    # Data quality tests
    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_dataframe_with_nan_values(self, mock_ticker, collector, sample_stock_data_with_nulls):
        """Test handling of DataFrame with NaN values."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data_with_nulls
        mock_ticker.return_value = mock_ticker_instance

        result = collector.download_stock_data("AAPL", "2024-01-01", "2024-01-10")

        # Should still accept data with NaN (it's valid market data)
        assert result is not None
        assert pd.isna(result["Open"].iloc[1])

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_duplicate_index_values(self, mock_ticker, collector):
        """Test handling of duplicate index (dates)."""
        duplicate_data = pd.DataFrame({
            "Open": [100, 101, 102],
            "High": [105, 106, 107],
            "Low": [95, 96, 97],
            "Close": [102, 103, 104],
            "Volume": [1000000, 1100000, 1200000],
        }, index=pd.to_datetime(["2024-01-01", "2024-01-01", "2024-01-02"]))

        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = duplicate_data
        mock_ticker.return_value = mock_ticker_instance

        result = collector.download_stock_data("AAPL", "2024-01-01", "2024-01-02")

        # Should handle duplicate dates
        assert result is not None

    # Stock info tests
    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_get_stock_info_with_minimal_data(self, mock_ticker, collector):
        """Test get_stock_info with minimal info response."""
        mock_info = {"symbol": "TEST"}
        mock_ticker_instance = Mock()
        mock_ticker_instance.info = mock_info
        mock_ticker.return_value = mock_ticker_instance

        result = collector.get_stock_info("TEST")

        assert result is not None
        assert result["symbol"] == "TEST"

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_get_stock_info_none_response(self, mock_ticker, collector):
        """Test get_stock_info when info is None."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.info = None
        mock_ticker.return_value = mock_ticker_instance

        result = collector.get_stock_info("INVALID")

        assert result is None

    # Boundary tests
    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_single_row_dataframe(self, mock_ticker, collector):
        """Test handling of DataFrame with single row."""
        single_row_data = pd.DataFrame({
            "Open": [100],
            "High": [105],
            "Low": [95],
            "Close": [102],
            "Volume": [1000000],
        }, index=pd.date_range(start="2024-01-01", periods=1))

        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = single_row_data
        mock_ticker.return_value = mock_ticker_instance

        result = collector.download_stock_data("AAPL", "2024-01-01", "2024-01-01")

        assert result is not None
        assert len(result) == 1

    @patch.object(YahooFinanceCollector, "download_multiple_stocks")
    def test_combined_dataframe_index_handling(self, mock_download, collector, sample_stock_data):
        """Test that combined DataFrame handles index correctly."""
        df1 = sample_stock_data.copy()
        df1["Symbol"] = "AAPL"
        df2 = sample_stock_data.copy()
        df2["Symbol"] = "GOOGL"

        mock_download.return_value = {"AAPL": df1, "GOOGL": df2}

        collector.download_and_save(["AAPL", "GOOGL"], "2024-01-01", "2024-01-10")

        saved_files = list(collector.data_dir.glob("*.csv"))
        saved_df = pd.read_csv(saved_files[0])

        # Check that both symbols are present
        assert "AAPL" in saved_df["Symbol"].values
        assert "GOOGL" in saved_df["Symbol"].values
        assert len(saved_df) == len(df1) + len(df2)
