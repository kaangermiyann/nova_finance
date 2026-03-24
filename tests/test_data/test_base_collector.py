"""Tests for BaseCollector abstract class."""
import pytest
import pandas as pd
from pathlib import Path
from abc import ABC
from src.data.collectors.base import BaseCollector


class ConcreteCollector(BaseCollector):
    """Concrete implementation of BaseCollector for testing."""

    def download_and_save(self, *args, **kwargs):
        """Concrete implementation of abstract method."""
        pass


class TestBaseCollector:
    """Test suite for BaseCollector."""

    def test_initialization_with_custom_dir(self, tmp_path):
        """Test collector initialization with custom directory."""
        custom_dir = tmp_path / "custom_data"
        collector = ConcreteCollector(data_dir=custom_dir)

        assert collector.data_dir == custom_dir
        assert collector.data_dir.exists()

    def test_initialization_creates_directory(self, tmp_path):
        """Test that initialization creates directory if it doesn't exist."""
        data_dir = tmp_path / "new_dir" / "nested"
        assert not data_dir.exists()

        collector = ConcreteCollector(data_dir=data_dir)

        assert collector.data_dir.exists()
        assert collector.data_dir.is_dir()

    def test_initialization_default_dir(self):
        """Test collector initialization with default directory."""
        collector = ConcreteCollector()

        assert collector.data_dir is not None
        assert "data/raw" in str(collector.data_dir)
        assert collector.data_dir.exists()

    def test_validate_dataframe_valid(self):
        """Test _validate_dataframe with valid DataFrame."""
        collector = ConcreteCollector()
        df = pd.DataFrame({
            "Open": [100, 101],
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [102, 103],
            "Volume": [1000000, 1100000],
        })
        required_columns = ["Open", "High", "Low", "Close", "Volume"]

        result = collector._validate_dataframe(df, required_columns)

        assert result is True

    def test_validate_dataframe_missing_columns(self):
        """Test _validate_dataframe with missing columns."""
        collector = ConcreteCollector()
        df = pd.DataFrame({
            "Open": [100, 101],
            "Close": [102, 103],
        })
        required_columns = ["Open", "High", "Low", "Close", "Volume"]

        result = collector._validate_dataframe(df, required_columns)

        assert result is False

    def test_validate_dataframe_empty(self):
        """Test _validate_dataframe with empty DataFrame."""
        collector = ConcreteCollector()
        df = pd.DataFrame()
        required_columns = ["Open", "Close"]

        result = collector._validate_dataframe(df, required_columns)

        assert result is False

    def test_validate_dataframe_none(self):
        """Test _validate_dataframe with None."""
        collector = ConcreteCollector()
        required_columns = ["Open", "Close"]

        result = collector._validate_dataframe(None, required_columns)

        assert result is False

    def test_validate_dataframe_extra_columns(self):
        """Test _validate_dataframe with extra columns (should pass)."""
        collector = ConcreteCollector()
        df = pd.DataFrame({
            "Open": [100, 101],
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [102, 103],
            "Volume": [1000000, 1100000],
            "Symbol": ["AAPL", "AAPL"],
            "Adj Close": [102, 103],
        })
        required_columns = ["Open", "High", "Low", "Close", "Volume"]

        result = collector._validate_dataframe(df, required_columns)

        assert result is True

    def test_validate_dataframe_empty_required_list(self):
        """Test _validate_dataframe with empty required columns list."""
        collector = ConcreteCollector()
        df = pd.DataFrame({"Open": [100, 101]})
        required_columns = []

        result = collector._validate_dataframe(df, required_columns)

        assert result is True

    def test_cannot_instantiate_base_collector_directly(self):
        """Test that BaseCollector cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseCollector()

    def test_download_and_save_is_abstract(self):
        """Test that download_and_save is an abstract method."""
        assert hasattr(BaseCollector, 'download_and_save')
        assert getattr(BaseCollector.download_and_save, '__isabstractmethod__', False)

    def test_data_dir_is_path_object(self, tmp_path):
        """Test that data_dir is a Path object."""
        collector = ConcreteCollector(data_dir=tmp_path)

        assert isinstance(collector.data_dir, Path)

    def test_data_dir_string_conversion(self, tmp_path):
        """Test initialization with string path."""
        string_path = str(tmp_path / "string_dir")
        collector = ConcreteCollector(data_dir=string_path)

        assert isinstance(collector.data_dir, Path)
        assert collector.data_dir.exists()
