"""Integration tests for data collectors.

These tests verify end-to-end workflows and integration between components.
They use mocks for external APIs but test real file I/O and data transformations.
"""
import pytest
import pandas as pd
from pathlib import Path
from unittest.mock import Mock, patch
from src.data.collectors.yahoo_finance import YahooFinanceCollector


@pytest.fixture
def integration_collector(tmp_path):
    """Create collector for integration tests."""
    return YahooFinanceCollector(data_dir=tmp_path)


class TestDataCollectionIntegration:
    """Integration tests for data collection workflow."""

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_full_download_and_save_workflow(self, mock_ticker, integration_collector, sample_stock_data):
        """Test complete workflow: download -> process -> save -> verify."""
        # Setup mock
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        # Execute full workflow
        symbol = "AAPL"
        start_date = "2024-01-01"
        end_date = "2024-01-10"

        integration_collector.download_and_save(symbol, start_date, end_date)

        # Verify file was created
        expected_filename = f"{symbol}_{start_date}_{end_date}.csv"
        saved_file = integration_collector.data_dir / expected_filename
        assert saved_file.exists()

        # Verify file contents
        loaded_df = pd.read_csv(saved_file)
        assert len(loaded_df) == len(sample_stock_data)
        assert "Symbol" in loaded_df.columns
        assert all(loaded_df["Symbol"] == symbol)
        assert all(col in loaded_df.columns for col in ["Open", "High", "Low", "Close", "Volume"])

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_multiple_stocks_integration(self, mock_ticker, integration_collector, sample_stock_data):
        """Test downloading and saving multiple stocks."""
        # Setup mock
        def create_mock_data(symbol):
            df = sample_stock_data.copy()
            df["Open"] = df["Open"] * (ord(symbol[0]) / 100)  # Different data per symbol
            return df

        def mock_history(*args, **kwargs):
            return create_mock_data("AAPL")

        mock_ticker_instance = Mock()
        mock_ticker_instance.history = mock_history
        mock_ticker.return_value = mock_ticker_instance

        # Execute
        symbols = ["AAPL", "GOOGL", "MSFT"]
        start_date = "2024-01-01"
        end_date = "2024-01-10"

        integration_collector.download_and_save(symbols, start_date, end_date)

        # Verify
        saved_files = list(integration_collector.data_dir.glob("*.csv"))
        assert len(saved_files) == 1

        loaded_df = pd.read_csv(saved_files[0])
        assert len(loaded_df) == len(sample_stock_data) * len(symbols)

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_sequential_downloads_different_files(self, mock_ticker, integration_collector, sample_stock_data):
        """Test downloading multiple datasets to different files."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        # Download first dataset
        integration_collector.download_and_save("AAPL", "2024-01-01", "2024-01-31", filename="january.csv")

        # Download second dataset
        integration_collector.download_and_save("AAPL", "2024-02-01", "2024-02-29", filename="february.csv")

        # Verify both files exist
        assert (integration_collector.data_dir / "january.csv").exists()
        assert (integration_collector.data_dir / "february.csv").exists()

        # Verify they're different files
        jan_df = pd.read_csv(integration_collector.data_dir / "january.csv")
        feb_df = pd.read_csv(integration_collector.data_dir / "february.csv")
        assert len(jan_df) == len(sample_stock_data)
        assert len(feb_df) == len(sample_stock_data)

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_data_directory_structure(self, mock_ticker, integration_collector, sample_stock_data):
        """Test that data directory structure is maintained correctly."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        # Download data
        integration_collector.download_and_save("AAPL", "2024-01-01", "2024-01-10")

        # Verify directory structure
        assert integration_collector.data_dir.exists()
        assert integration_collector.data_dir.is_dir()

        # Verify files are in correct location
        csv_files = list(integration_collector.data_dir.glob("*.csv"))
        assert len(csv_files) > 0
        assert all(f.parent == integration_collector.data_dir for f in csv_files)

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_error_recovery_partial_download(self, mock_ticker, integration_collector, sample_stock_data):
        """Test that partial failures don't prevent other downloads."""
        # Setup mock - some succeed, some fail
        call_count = [0]

        def mock_history(*args, **kwargs):
            call_count[0] += 1
            if call_count[0] == 2:  # Second call fails
                raise Exception("API Error")
            return sample_stock_data.copy()

        mock_ticker_instance = Mock()
        mock_ticker_instance.history = mock_history
        mock_ticker.return_value = mock_ticker_instance

        # Download multiple stocks (one will fail)
        symbols = ["AAPL", "FAIL", "GOOGL"]

        # This should not raise, but silently skip failed symbol
        integration_collector.download_and_save(symbols, "2024-01-01", "2024-01-10")

        # Verify partial success - should have 2 symbols worth of data
        saved_files = list(integration_collector.data_dir.glob("*.csv"))
        loaded_df = pd.read_csv(saved_files[0])

        # Should have data for 2 out of 3 symbols
        assert len(loaded_df) == len(sample_stock_data) * 2

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_csv_format_compatibility(self, mock_ticker, integration_collector, sample_stock_data):
        """Test that saved CSV can be read by standard pandas operations."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        # Save data
        integration_collector.download_and_save("AAPL", "2024-01-01", "2024-01-10")

        # Load and verify with various pandas methods
        saved_file = list(integration_collector.data_dir.glob("*.csv"))[0]

        # Method 1: Standard read_csv
        df1 = pd.read_csv(saved_file)
        assert not df1.empty

        # Method 2: With index_col
        df2 = pd.read_csv(saved_file, index_col=0)
        assert not df2.empty

        # Method 3: Parse dates
        df3 = pd.read_csv(saved_file, parse_dates=True)
        assert not df3.empty

        # Verify data integrity
        assert df1.shape == df2.shape == df3.shape


class TestDataValidationIntegration:
    """Integration tests for data validation workflows."""

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_invalid_data_filtered_out(self, mock_ticker, integration_collector):
        """Test that invalid data is filtered during collection."""
        # Mock returns data missing required columns
        invalid_data = pd.DataFrame({"Open": [100], "Close": [102]})

        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = invalid_data
        mock_ticker.return_value = mock_ticker_instance

        # Should raise ValueError because no valid data
        with pytest.raises(ValueError, match="No data was downloaded"):
            integration_collector.download_and_save("INVALID", "2024-01-01", "2024-01-10")

        # Verify no files were created
        csv_files = list(integration_collector.data_dir.glob("*.csv"))
        assert len(csv_files) == 0

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_data_types_preserved(self, mock_ticker, integration_collector, sample_stock_data):
        """Test that data types are preserved through save/load cycle."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        # Save data
        integration_collector.download_and_save("AAPL", "2024-01-01", "2024-01-10")

        # Load and check types
        saved_file = list(integration_collector.data_dir.glob("*.csv"))[0]
        loaded_df = pd.read_csv(saved_file)

        # Numeric columns should be numeric
        assert pd.api.types.is_numeric_dtype(loaded_df["Open"])
        assert pd.api.types.is_numeric_dtype(loaded_df["High"])
        assert pd.api.types.is_numeric_dtype(loaded_df["Low"])
        assert pd.api.types.is_numeric_dtype(loaded_df["Close"])
        assert pd.api.types.is_numeric_dtype(loaded_df["Volume"])

        # Symbol should be string
        assert pd.api.types.is_object_dtype(loaded_df["Symbol"])

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_stock_info_integration(self, mock_ticker, integration_collector, sample_company_info):
        """Test stock info retrieval integration."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.info = sample_company_info
        mock_ticker.return_value = mock_ticker_instance

        # Get info
        info = integration_collector.get_stock_info("AAPL")

        # Verify complete info structure
        assert info is not None
        assert "symbol" in info
        assert "longName" in info
        assert "sector" in info
        assert "industry" in info
        assert info["symbol"] == "AAPL"


class TestFileSystemIntegration:
    """Integration tests for file system operations."""

    def test_nested_directory_creation(self, tmp_path):
        """Test creation of nested directory structure."""
        nested_path = tmp_path / "level1" / "level2" / "level3" / "data"
        collector = YahooFinanceCollector(data_dir=nested_path)

        assert collector.data_dir.exists()
        assert collector.data_dir == nested_path

    def test_permission_handling(self, tmp_path):
        """Test handling of directory permissions."""
        data_dir = tmp_path / "data"
        collector = YahooFinanceCollector(data_dir=data_dir)

        # Directory should be readable and writable
        assert data_dir.exists()
        assert (data_dir / "test.txt").write_text("test") == 4  # Can write
        assert (data_dir / "test.txt").read_text() == "test"  # Can read

    @patch("src.data.collectors.yahoo_finance.yf.Ticker")
    def test_concurrent_file_operations(self, mock_ticker, tmp_path, sample_stock_data):
        """Test multiple collectors operating on same directory."""
        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = sample_stock_data
        mock_ticker.return_value = mock_ticker_instance

        data_dir = tmp_path / "shared"

        # Create two collectors sharing same directory
        collector1 = YahooFinanceCollector(data_dir=data_dir)
        collector2 = YahooFinanceCollector(data_dir=data_dir)

        # Both write different files
        collector1.download_and_save("AAPL", "2024-01-01", "2024-01-10", filename="file1.csv")
        collector2.download_and_save("GOOGL", "2024-01-01", "2024-01-10", filename="file2.csv")

        # Verify both files exist
        assert (data_dir / "file1.csv").exists()
        assert (data_dir / "file2.csv").exists()

        # Verify they're different
        df1 = pd.read_csv(data_dir / "file1.csv")
        df2 = pd.read_csv(data_dir / "file2.csv")
        assert "AAPL" in df1["Symbol"].values[0] or "GOOGL" in df2["Symbol"].values[0]
