"""Tests for DataLoader."""
import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from src.data.loaders.data_loader import DataLoader, DataLoadError, DataSaveError


@pytest.fixture
def test_csv_file(tmp_path, sample_stock_data):
    """Create a test CSV file."""
    filepath = tmp_path / "test_data.csv"
    sample_stock_data.to_csv(filepath, index=True)
    return filepath


@pytest.fixture
def test_empty_csv_file(tmp_path):
    """Create an empty CSV file."""
    filepath = tmp_path / "empty.csv"
    filepath.touch()
    return filepath


@pytest.fixture
def test_invalid_csv_file(tmp_path):
    """Create an invalid CSV file."""
    filepath = tmp_path / "invalid.csv"
    filepath.write_text("invalid,csv,content\nwith,broken\nrows")
    return filepath


@pytest.fixture
def test_data_directory(tmp_path, sample_stock_data):
    """Create directory with multiple test files."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    # Create multiple CSV files
    for i, symbol in enumerate(['AAPL', 'GOOGL', 'MSFT']):
        df = sample_stock_data.copy()
        df['Symbol'] = symbol
        filepath = data_dir / f"{symbol}_data.csv"
        df.to_csv(filepath, index=True)

    return data_dir


class TestLoadStockData:
    """Test suite for load_stock_data function."""

    def test_load_stock_data_csv_success(self, test_csv_file, sample_stock_data):
        """Test successful loading of CSV file."""
        df = DataLoader.load_stock_data(test_csv_file)

        assert df is not None
        assert len(df) == len(sample_stock_data)
        assert list(df.columns) == list(sample_stock_data.columns)

    def test_load_stock_data_with_index_col(self, tmp_path, sample_stock_data):
        """Test loading CSV with specific index column."""
        filepath = tmp_path / "test_indexed.csv"
        sample_stock_data.to_csv(filepath, index=True)

        df = DataLoader.load_stock_data(filepath, index_col=0)

        assert df.index.name == sample_stock_data.index.name or df.index.name is not None

    def test_load_stock_data_without_validation(self, test_csv_file):
        """Test loading without validation."""
        df = DataLoader.load_stock_data(test_csv_file, validate=False)

        assert df is not None
        assert not df.empty

    def test_load_stock_data_file_not_found(self):
        """Test loading non-existent file."""
        with pytest.raises(DataLoadError, match="File not found"):
            DataLoader.load_stock_data("nonexistent.csv")

    def test_load_stock_data_empty_file(self, test_empty_csv_file):
        """Test loading empty file."""
        with pytest.raises(DataLoadError, match="File is empty"):
            DataLoader.load_stock_data(test_empty_csv_file)

    def test_load_stock_data_unsupported_format(self, tmp_path):
        """Test loading unsupported file format."""
        filepath = tmp_path / "test.txt"
        filepath.write_text("some text")

        with pytest.raises(DataLoadError, match="Unsupported file format"):
            DataLoader.load_stock_data(filepath)

    def test_load_stock_data_path_object(self, test_csv_file, sample_stock_data):
        """Test loading with Path object."""
        df = DataLoader.load_stock_data(Path(test_csv_file))

        assert len(df) == len(sample_stock_data)

    def test_load_stock_data_string_path(self, test_csv_file, sample_stock_data):
        """Test loading with string path."""
        df = DataLoader.load_stock_data(str(test_csv_file))

        assert len(df) == len(sample_stock_data)

    def test_load_stock_data_additional_kwargs(self, tmp_path, sample_stock_data):
        """Test loading with additional pandas kwargs."""
        filepath = tmp_path / "test.csv"
        sample_stock_data.to_csv(filepath, index=True)

        # Load only first 5 rows
        df = DataLoader.load_stock_data(filepath, nrows=5)

        assert len(df) == 5

    def test_load_stock_data_parse_dates_false(self, test_csv_file):
        """Test loading without parsing dates."""
        df = DataLoader.load_stock_data(test_csv_file, parse_dates=False)

        assert df is not None

    def test_load_stock_data_parquet(self, tmp_path, sample_stock_data):
        """Test loading parquet file."""
        filepath = tmp_path / "test.parquet"
        sample_stock_data.to_parquet(filepath)

        df = DataLoader.load_stock_data(filepath)

        assert len(df) == len(sample_stock_data)

    def test_load_stock_data_json(self, tmp_path, sample_stock_data):
        """Test loading JSON file."""
        filepath = tmp_path / "test.json"
        sample_stock_data.to_json(filepath)

        df = DataLoader.load_stock_data(filepath)

        assert len(df) == len(sample_stock_data)


class TestLoadMultipleStocks:
    """Test suite for load_multiple_stocks function."""

    def test_load_multiple_stocks_success(self, test_data_directory):
        """Test loading multiple stock files."""
        result = DataLoader.load_multiple_stocks(test_data_directory)

        assert isinstance(result, dict)
        assert len(result) == 3
        assert all(isinstance(df, pd.DataFrame) for df in result.values())

    def test_load_multiple_stocks_combine(self, test_data_directory, sample_stock_data):
        """Test loading and combining multiple files."""
        result = DataLoader.load_multiple_stocks(
            test_data_directory,
            combine=True
        )

        assert isinstance(result, pd.DataFrame)
        # Should have 3x the rows (3 files)
        assert len(result) == len(sample_stock_data) * 3

    def test_load_multiple_stocks_custom_pattern(self, test_data_directory):
        """Test loading with custom pattern."""
        result = DataLoader.load_multiple_stocks(
            test_data_directory,
            pattern="AAPL*.csv"
        )

        assert len(result) == 1
        assert 'AAPL_data.csv' in result

    def test_load_multiple_stocks_directory_not_found(self):
        """Test loading from non-existent directory."""
        with pytest.raises(DataLoadError, match="Directory not found"):
            DataLoader.load_multiple_stocks("nonexistent_dir")

    def test_load_multiple_stocks_not_a_directory(self, test_csv_file):
        """Test loading when path is not a directory."""
        with pytest.raises(DataLoadError, match="not a directory"):
            DataLoader.load_multiple_stocks(test_csv_file)

    def test_load_multiple_stocks_no_matching_files(self, tmp_path):
        """Test loading when no files match pattern."""
        data_dir = tmp_path / "empty_dir"
        data_dir.mkdir()

        with pytest.raises(DataLoadError, match="No files matching pattern"):
            DataLoader.load_multiple_stocks(data_dir, pattern="*.csv")

    def test_load_multiple_stocks_partial_failure(self, tmp_path, sample_stock_data):
        """Test loading when some files fail."""
        data_dir = tmp_path / "data"
        data_dir.mkdir()

        # Create valid file
        valid_file = data_dir / "valid.csv"
        sample_stock_data.to_csv(valid_file)

        # Create invalid file
        invalid_file = data_dir / "invalid.csv"
        invalid_file.write_text("invalid,data\n")

        result = DataLoader.load_multiple_stocks(data_dir, validate=False)

        # Should load at least the valid file
        assert len(result) >= 1
        assert 'valid.csv' in result

    def test_load_multiple_stocks_all_files_fail(self, tmp_path):
        """Test loading when all files fail."""
        data_dir = tmp_path / "data"
        data_dir.mkdir()

        # Create only invalid files
        for i in range(3):
            invalid_file = data_dir / f"invalid{i}.csv"
            invalid_file.write_text("invalid\n")

        with pytest.raises(DataLoadError, match="Failed to load any files"):
            DataLoader.load_multiple_stocks(data_dir)

    def test_load_multiple_stocks_without_validation(self, test_data_directory):
        """Test loading without validation."""
        result = DataLoader.load_multiple_stocks(
            test_data_directory,
            validate=False
        )

        assert len(result) == 3


class TestSaveDataFrame:
    """Test suite for save_dataframe function."""

    def test_save_dataframe_csv_success(self, tmp_path, sample_stock_data):
        """Test successful saving to CSV."""
        filepath = tmp_path / "output.csv"

        result_path = DataLoader.save_dataframe(sample_stock_data, filepath)

        assert result_path == filepath
        assert filepath.exists()

        # Verify can load it back
        loaded_df = pd.read_csv(filepath)
        assert len(loaded_df) == len(sample_stock_data)

    def test_save_dataframe_parquet(self, tmp_path, sample_stock_data):
        """Test saving to parquet format."""
        filepath = tmp_path / "output.parquet"

        DataLoader.save_dataframe(sample_stock_data, filepath)

        assert filepath.exists()
        loaded_df = pd.read_parquet(filepath)
        assert len(loaded_df) == len(sample_stock_data)

    def test_save_dataframe_json(self, tmp_path, sample_stock_data):
        """Test saving to JSON format."""
        filepath = tmp_path / "output.json"

        DataLoader.save_dataframe(sample_stock_data, filepath)

        assert filepath.exists()
        loaded_df = pd.read_json(filepath)
        assert len(loaded_df) == len(sample_stock_data)

    def test_save_dataframe_explicit_format(self, tmp_path, sample_stock_data):
        """Test saving with explicit format parameter."""
        filepath = tmp_path / "output"  # No extension

        DataLoader.save_dataframe(sample_stock_data, filepath, format='csv')

        assert filepath.exists()

    def test_save_dataframe_create_directories(self, tmp_path, sample_stock_data):
        """Test automatic directory creation."""
        filepath = tmp_path / "nested" / "dirs" / "output.csv"

        DataLoader.save_dataframe(sample_stock_data, filepath, create_dirs=True)

        assert filepath.exists()
        assert filepath.parent.exists()

    def test_save_dataframe_no_create_directories(self, tmp_path, sample_stock_data):
        """Test saving without creating directories."""
        filepath = tmp_path / "nested" / "output.csv"

        with pytest.raises(DataSaveError):
            DataLoader.save_dataframe(
                sample_stock_data,
                filepath,
                create_dirs=False
            )

    def test_save_dataframe_overwrite_true(self, tmp_path, sample_stock_data):
        """Test overwriting existing file."""
        filepath = tmp_path / "output.csv"

        # Save first time
        DataLoader.save_dataframe(sample_stock_data, filepath)

        # Save again with overwrite=True
        DataLoader.save_dataframe(sample_stock_data, filepath, overwrite=True)

        assert filepath.exists()

    def test_save_dataframe_overwrite_false(self, tmp_path, sample_stock_data):
        """Test not overwriting existing file."""
        filepath = tmp_path / "output.csv"

        # Save first time
        DataLoader.save_dataframe(sample_stock_data, filepath)

        # Try to save again with overwrite=False
        with pytest.raises(DataSaveError, match="already exists"):
            DataLoader.save_dataframe(sample_stock_data, filepath, overwrite=False)

    def test_save_dataframe_empty_dataframe(self, tmp_path):
        """Test saving empty DataFrame."""
        filepath = tmp_path / "output.csv"

        with pytest.raises(ValueError, match="empty"):
            DataLoader.save_dataframe(pd.DataFrame(), filepath)

    def test_save_dataframe_none_dataframe(self, tmp_path):
        """Test saving None."""
        filepath = tmp_path / "output.csv"

        with pytest.raises(ValueError, match="None"):
            DataLoader.save_dataframe(None, filepath)

    def test_save_dataframe_unsupported_format(self, tmp_path, sample_stock_data):
        """Test saving with unsupported format."""
        filepath = tmp_path / "output.txt"

        with pytest.raises(DataSaveError, match="Unsupported format"):
            DataLoader.save_dataframe(sample_stock_data, filepath)

    def test_save_dataframe_no_format_inference(self, tmp_path, sample_stock_data):
        """Test saving without format and no extension."""
        filepath = tmp_path / "output"

        with pytest.raises(DataSaveError, match="Could not determine file format"):
            DataLoader.save_dataframe(sample_stock_data, filepath)

    def test_save_dataframe_custom_kwargs_csv(self, tmp_path, sample_stock_data):
        """Test saving CSV with custom kwargs."""
        filepath = tmp_path / "output.csv"

        DataLoader.save_dataframe(
            sample_stock_data,
            filepath,
            index=False,  # Don't save index
            compression='gzip'
        )

        assert filepath.with_suffix('.csv.gz').exists() or filepath.exists()

    def test_save_dataframe_returns_path(self, tmp_path, sample_stock_data):
        """Test that save_dataframe returns Path object."""
        filepath = tmp_path / "output.csv"

        result = DataLoader.save_dataframe(sample_stock_data, filepath)

        assert isinstance(result, Path)
        assert result == filepath


class TestGetFileInfo:
    """Test suite for get_file_info function."""

    def test_get_file_info_success(self, test_csv_file):
        """Test getting file info."""
        info = DataLoader.get_file_info(test_csv_file)

        assert 'name' in info
        assert 'path' in info
        assert 'size_bytes' in info
        assert 'size_mb' in info
        assert 'extension' in info
        assert info['exists'] is True
        assert info['is_file'] is True

    def test_get_file_info_file_not_found(self):
        """Test getting info for non-existent file."""
        with pytest.raises(DataLoadError, match="File not found"):
            DataLoader.get_file_info("nonexistent.csv")

    def test_get_file_info_extension(self, test_csv_file):
        """Test file extension detection."""
        info = DataLoader.get_file_info(test_csv_file)

        assert info['extension'] == '.csv'

    def test_get_file_info_size(self, test_csv_file):
        """Test file size calculation."""
        info = DataLoader.get_file_info(test_csv_file)

        assert info['size_bytes'] > 0
        assert info['size_mb'] > 0

    def test_get_file_info_csv_row_estimate(self, test_csv_file):
        """Test CSV row count estimation."""
        info = DataLoader.get_file_info(test_csv_file)

        # CSV files should have estimated_rows
        if 'estimated_rows' in info:
            assert info['estimated_rows'] > 0


class TestListDataFiles:
    """Test suite for list_data_files function."""

    def test_list_data_files_basic(self, test_data_directory):
        """Test listing files in directory."""
        files = DataLoader.list_data_files(test_data_directory)

        assert isinstance(files, list)
        assert len(files) == 3
        assert all(isinstance(f, Path) for f in files)

    def test_list_data_files_custom_pattern(self, test_data_directory):
        """Test listing with custom pattern."""
        files = DataLoader.list_data_files(test_data_directory, pattern="AAPL*.csv")

        assert len(files) == 1

    def test_list_data_files_detailed(self, test_data_directory):
        """Test listing with detailed info."""
        files = DataLoader.list_data_files(test_data_directory, detailed=True)

        assert isinstance(files, list)
        assert len(files) == 3
        assert all(isinstance(info, dict) for info in files)
        assert all('name' in info for info in files)

    def test_list_data_files_directory_not_found(self):
        """Test listing non-existent directory."""
        with pytest.raises(DataLoadError, match="Directory not found"):
            DataLoader.list_data_files("nonexistent_dir")

    def test_list_data_files_empty_directory(self, tmp_path):
        """Test listing empty directory."""
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()

        files = DataLoader.list_data_files(empty_dir)

        assert files == []

    def test_list_data_files_sorted(self, test_data_directory):
        """Test that files are returned sorted."""
        files = DataLoader.list_data_files(test_data_directory)

        file_names = [f.name for f in files]
        assert file_names == sorted(file_names)


class TestIntegration:
    """Integration tests for DataLoader workflows."""

    def test_save_and_load_cycle(self, tmp_path, sample_stock_data):
        """Test complete save and load cycle."""
        filepath = tmp_path / "cycle_test.csv"

        # Save
        DataLoader.save_dataframe(sample_stock_data, filepath)

        # Load
        loaded_df = DataLoader.load_stock_data(filepath)

        # Compare
        assert len(loaded_df) == len(sample_stock_data)
        assert list(loaded_df.columns) == list(sample_stock_data.columns)

    def test_save_load_multiple_formats(self, tmp_path, sample_stock_data):
        """Test saving and loading different formats."""
        formats = ['csv', 'parquet', 'json']

        for fmt in formats:
            filepath = tmp_path / f"test.{fmt}"

            # Save
            DataLoader.save_dataframe(sample_stock_data, filepath)

            # Load
            loaded_df = DataLoader.load_stock_data(filepath)

            assert len(loaded_df) == len(sample_stock_data)

    def test_batch_save_and_load(self, tmp_path, sample_stock_data):
        """Test saving multiple files and loading them all."""
        data_dir = tmp_path / "batch"
        data_dir.mkdir()

        symbols = ['AAPL', 'GOOGL', 'MSFT']

        # Save multiple files
        for symbol in symbols:
            df = sample_stock_data.copy()
            df['Symbol'] = symbol
            filepath = data_dir / f"{symbol}.csv"
            DataLoader.save_dataframe(df, filepath)

        # Load all files
        loaded_data = DataLoader.load_multiple_stocks(data_dir)

        assert len(loaded_data) == 3
        assert all(symbol in f"{k}" for k in loaded_data.keys() for symbol in symbols)

    def test_workflow_with_file_info(self, tmp_path, sample_stock_data):
        """Test workflow using file info."""
        filepath = tmp_path / "test.csv"

        # Save
        DataLoader.save_dataframe(sample_stock_data, filepath)

        # Get info
        info = DataLoader.get_file_info(filepath)

        assert info['exists'] is True
        assert info['size_bytes'] > 0

        # Load
        loaded_df = DataLoader.load_stock_data(filepath)

        assert len(loaded_df) == len(sample_stock_data)

    def test_directory_listing_and_loading(self, test_data_directory):
        """Test listing directory then loading files."""
        # List files
        files = DataLoader.list_data_files(test_data_directory)

        assert len(files) > 0

        # Load each file
        for filepath in files:
            df = DataLoader.load_stock_data(filepath)
            assert not df.empty
