"""Tests for DataValidator."""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.data.processors.validator import DataValidator, ValidationError


class TestValidateStockData:
    """Test suite for validate_stock_data function."""

    def test_validate_stock_data_valid(self, sample_stock_data):
        """Test validation of valid stock data."""
        is_valid, errors = DataValidator.validate_stock_data(
            sample_stock_data,
            raise_on_error=False
        )

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_stock_data_missing_columns(self):
        """Test validation with missing required columns."""
        df = pd.DataFrame({
            "Open": [100, 101],
            "Close": [102, 103],
            # Missing: High, Low, Volume
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("Missing required columns" in err for err in errors)

    def test_validate_stock_data_null_values(self, sample_stock_data_with_nulls):
        """Test validation with null values."""
        is_valid, errors = DataValidator.validate_stock_data(
            sample_stock_data_with_nulls,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("null values" in err for err in errors)

    def test_validate_stock_data_negative_prices(self):
        """Test validation with negative prices."""
        df = pd.DataFrame({
            "Open": [-100, 101],  # Negative price
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [102, 103],
            "Volume": [1000, 1100],
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("non-positive values" in err for err in errors)

    def test_validate_stock_data_negative_volume(self):
        """Test validation with negative volume."""
        df = pd.DataFrame({
            "Open": [100, 101],
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [102, 103],
            "Volume": [-1000, 1100],  # Negative volume
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("negative values" in err for err in errors)

    def test_validate_stock_data_high_low_violation(self):
        """Test validation when High < Low."""
        df = pd.DataFrame({
            "Open": [100, 101],
            "High": [95, 106],  # High < Low for first row
            "Low": [105, 96],
            "Close": [102, 103],
            "Volume": [1000, 1100],
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("High < Low" in err for err in errors)

    def test_validate_stock_data_high_open_violation(self):
        """Test validation when High < Open."""
        df = pd.DataFrame({
            "Open": [110, 101],  # Open > High for first row
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [102, 103],
            "Volume": [1000, 1100],
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("High < Open" in err for err in errors)

    def test_validate_stock_data_high_close_violation(self):
        """Test validation when High < Close."""
        df = pd.DataFrame({
            "Open": [100, 101],
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [110, 103],  # Close > High for first row
            "Volume": [1000, 1100],
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("High < Close" in err for err in errors)

    def test_validate_stock_data_low_open_violation(self):
        """Test validation when Low > Open."""
        df = pd.DataFrame({
            "Open": [100, 101],
            "High": [105, 106],
            "Low": [102, 96],  # Low > Open for first row
            "Close": [103, 103],
            "Volume": [1000, 1100],
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("Low > Open" in err for err in errors)

    def test_validate_stock_data_low_close_violation(self):
        """Test validation when Low > Close."""
        df = pd.DataFrame({
            "Open": [100, 101],
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [94, 103],  # Close < Low for first row
            "Volume": [1000, 1100],
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("Low > Close" in err for err in errors)

    def test_validate_stock_data_skip_ohlc_check(self):
        """Test validation with OHLC relationship check disabled."""
        df = pd.DataFrame({
            "Open": [110, 101],  # Would violate High < Open
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [102, 103],
            "Volume": [1000, 1100],
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            check_ohlc_relationship=False,
            raise_on_error=False
        )

        # Should pass because OHLC check is disabled
        assert is_valid is True

    def test_validate_stock_data_skip_volume_check(self):
        """Test validation with volume check disabled."""
        df = pd.DataFrame({
            "Open": [100, 101],
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [102, 103],
            "Volume": [-1000, 1100],  # Negative volume
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            check_positive_volume=False,
            raise_on_error=False
        )

        # Should pass because volume check is disabled
        assert is_valid is True

    def test_validate_stock_data_non_numeric_columns(self):
        """Test validation with non-numeric price columns."""
        df = pd.DataFrame({
            "Open": ["100", "101"],  # String instead of numeric
            "High": [105, 106],
            "Low": [95, 96],
            "Close": [102, 103],
            "Volume": [1000, 1100],
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("is not numeric" in err for err in errors)

    def test_validate_stock_data_custom_columns(self):
        """Test validation with custom required columns."""
        df = pd.DataFrame({
            "Price": [100, 101],
            "Qty": [1000, 1100],
        })

        is_valid, errors = DataValidator.validate_stock_data(
            df,
            required_columns=["Price", "Qty"],
            check_ohlc_relationship=False,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_stock_data_raise_on_error(self):
        """Test that validation raises exception when raise_on_error=True."""
        df = pd.DataFrame({"Open": [100]})  # Missing columns

        with pytest.raises(ValidationError):
            DataValidator.validate_stock_data(df, raise_on_error=True)

    def test_validate_stock_data_none(self):
        """Test validation with None DataFrame."""
        is_valid, errors = DataValidator.validate_stock_data(
            None,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("is None" in err for err in errors)

    def test_validate_stock_data_empty(self):
        """Test validation with empty DataFrame."""
        is_valid, errors = DataValidator.validate_stock_data(
            pd.DataFrame(),
            raise_on_error=False
        )

        assert is_valid is False
        assert any("is empty" in err for err in errors)


class TestValidateDateRange:
    """Test suite for validate_date_range function."""

    def test_validate_date_range_valid(self):
        """Test validation of valid date range."""
        start = datetime(2024, 1, 1)
        end = datetime(2024, 1, 31)

        is_valid, errors = DataValidator.validate_date_range(
            start,
            end,
            raise_on_error=False
        )

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_date_range_string_dates(self):
        """Test validation with string dates."""
        is_valid, errors = DataValidator.validate_date_range(
            "2024-01-01",
            "2024-01-31",
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_date_range_start_after_end(self):
        """Test validation when start > end."""
        start = datetime(2024, 12, 31)
        end = datetime(2024, 1, 1)

        is_valid, errors = DataValidator.validate_date_range(
            start,
            end,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("is after" in err for err in errors)

    def test_validate_date_range_future_dates(self):
        """Test validation with future dates."""
        future_start = datetime.now() + timedelta(days=30)
        future_end = datetime.now() + timedelta(days=60)

        is_valid, errors = DataValidator.validate_date_range(
            future_start,
            future_end,
            allow_future=False,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("in the future" in err for err in errors)

    def test_validate_date_range_allow_future(self):
        """Test validation allowing future dates."""
        future_start = datetime.now() + timedelta(days=30)
        future_end = datetime.now() + timedelta(days=60)

        is_valid, errors = DataValidator.validate_date_range(
            future_start,
            future_end,
            allow_future=True,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_date_range_max_range(self):
        """Test validation with max range constraint."""
        start = datetime(2024, 1, 1)
        end = datetime(2024, 12, 31)  # 365 days

        is_valid, errors = DataValidator.validate_date_range(
            start,
            end,
            max_range_days=180,  # Only allow 180 days
            raise_on_error=False
        )

        assert is_valid is False
        assert any("exceeds maximum" in err for err in errors)

    def test_validate_date_range_within_max(self):
        """Test validation within max range."""
        start = datetime(2024, 1, 1)
        end = datetime(2024, 3, 1)  # ~60 days

        is_valid, errors = DataValidator.validate_date_range(
            start,
            end,
            max_range_days=180,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_date_range_invalid_string_format(self):
        """Test validation with invalid date string format."""
        is_valid, errors = DataValidator.validate_date_range(
            "not-a-date",
            "2024-01-31",
            raise_on_error=False
        )

        assert is_valid is False
        assert any("Invalid" in err for err in errors)

    def test_validate_date_range_none_start(self):
        """Test validation with None start date."""
        is_valid, errors = DataValidator.validate_date_range(
            None,
            datetime(2024, 1, 31),
            raise_on_error=False
        )

        assert is_valid is False
        assert any("start_date is None" in err for err in errors)

    def test_validate_date_range_none_end(self):
        """Test validation with None end date."""
        is_valid, errors = DataValidator.validate_date_range(
            datetime(2024, 1, 1),
            None,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("end_date is None" in err for err in errors)

    def test_validate_date_range_raise_on_error(self):
        """Test that validation raises exception when raise_on_error=True."""
        with pytest.raises(ValidationError):
            DataValidator.validate_date_range(
                datetime(2024, 12, 31),
                datetime(2024, 1, 1),
                raise_on_error=True
            )


class TestValidateDataTypes:
    """Test suite for validate_data_types function."""

    def test_validate_data_types_valid(self):
        """Test validation with correct data types."""
        df = pd.DataFrame({
            "Price": [100.0, 101.0],
            "Volume": [1000, 1100],
            "Symbol": ["AAPL", "GOOGL"],
        })

        expected_types = {
            "Price": float,
            "Volume": int,
            "Symbol": str,
        }

        is_valid, errors = DataValidator.validate_data_types(
            df,
            expected_types,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_data_types_wrong_type(self):
        """Test validation with wrong data type."""
        df = pd.DataFrame({
            "Price": ["100", "101"],  # String instead of float
        })

        expected_types = {"Price": float}

        is_valid, errors = DataValidator.validate_data_types(
            df,
            expected_types,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("expected float" in err for err in errors)

    def test_validate_data_types_missing_column(self):
        """Test validation with missing column."""
        df = pd.DataFrame({
            "Price": [100.0, 101.0],
        })

        expected_types = {
            "Price": float,
            "Volume": int,  # Missing column
        }

        is_valid, errors = DataValidator.validate_data_types(
            df,
            expected_types,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("not found" in err for err in errors)

    def test_validate_data_types_datetime(self):
        """Test validation with datetime type."""
        df = pd.DataFrame({
            "Date": pd.date_range("2024-01-01", periods=3),
        })

        expected_types = {"Date": datetime}

        is_valid, errors = DataValidator.validate_data_types(
            df,
            expected_types,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_data_types_numpy_types(self):
        """Test validation with numpy types."""
        df = pd.DataFrame({
            "IntCol": np.array([1, 2, 3], dtype=np.int64),
            "FloatCol": np.array([1.0, 2.0, 3.0], dtype=np.float64),
        })

        expected_types = {
            "IntCol": np.int64,
            "FloatCol": np.float64,
        }

        is_valid, errors = DataValidator.validate_data_types(
            df,
            expected_types,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_data_types_empty_dataframe(self):
        """Test validation with empty DataFrame."""
        is_valid, errors = DataValidator.validate_data_types(
            pd.DataFrame(),
            {"Price": float},
            raise_on_error=False
        )

        assert is_valid is False

    def test_validate_data_types_raise_on_error(self):
        """Test that validation raises exception when raise_on_error=True."""
        df = pd.DataFrame({"Price": ["not_numeric"]})

        with pytest.raises(ValidationError):
            DataValidator.validate_data_types(
                df,
                {"Price": float},
                raise_on_error=True
            )


class TestValidateNoDuplicates:
    """Test suite for validate_no_duplicates function."""

    def test_validate_no_duplicates_valid(self, sample_stock_data):
        """Test validation with no duplicates."""
        is_valid, errors = DataValidator.validate_no_duplicates(
            sample_stock_data,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_no_duplicates_has_duplicates(self):
        """Test validation with duplicates."""
        df = pd.DataFrame({
            "A": [1, 2, 1],  # Duplicate row
            "B": [3, 4, 3],
        })

        is_valid, errors = DataValidator.validate_no_duplicates(
            df,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("duplicate rows" in err for err in errors)

    def test_validate_no_duplicates_subset(self):
        """Test validation with subset of columns."""
        df = pd.DataFrame({
            "Date": ["2024-01-01", "2024-01-02", "2024-01-01"],  # Duplicate date
            "Price": [100, 101, 102],  # Different prices
        })

        is_valid, errors = DataValidator.validate_no_duplicates(
            df,
            subset=["Date"],
            raise_on_error=False
        )

        assert is_valid is False

    def test_validate_no_duplicates_raise_on_error(self):
        """Test that validation raises exception when raise_on_error=True."""
        df = pd.DataFrame({"A": [1, 1]})

        with pytest.raises(ValidationError):
            DataValidator.validate_no_duplicates(df, raise_on_error=True)


class TestValidateIndexSorted:
    """Test suite for validate_index_sorted function."""

    def test_validate_index_sorted_ascending(self):
        """Test validation with sorted ascending index."""
        df = pd.DataFrame(
            {"A": [1, 2, 3]},
            index=[1, 2, 3]
        )

        is_valid, errors = DataValidator.validate_index_sorted(
            df,
            ascending=True,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_index_sorted_descending(self):
        """Test validation with sorted descending index."""
        df = pd.DataFrame(
            {"A": [1, 2, 3]},
            index=[3, 2, 1]
        )

        is_valid, errors = DataValidator.validate_index_sorted(
            df,
            ascending=False,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_index_not_sorted(self):
        """Test validation with unsorted index."""
        df = pd.DataFrame(
            {"A": [1, 2, 3]},
            index=[1, 3, 2]  # Not sorted
        )

        is_valid, errors = DataValidator.validate_index_sorted(
            df,
            ascending=True,
            raise_on_error=False
        )

        assert is_valid is False
        assert any("not sorted" in err for err in errors)

    def test_validate_index_sorted_datetime_index(self):
        """Test validation with datetime index."""
        df = pd.DataFrame(
            {"A": [1, 2, 3]},
            index=pd.date_range("2024-01-01", periods=3)
        )

        is_valid, errors = DataValidator.validate_index_sorted(
            df,
            ascending=True,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_index_sorted_single_row(self):
        """Test validation with single row (always sorted)."""
        df = pd.DataFrame({"A": [1]})

        is_valid, errors = DataValidator.validate_index_sorted(
            df,
            raise_on_error=False
        )

        assert is_valid is True

    def test_validate_index_sorted_raise_on_error(self):
        """Test that validation raises exception when raise_on_error=True."""
        df = pd.DataFrame({"A": [1, 2]}, index=[2, 1])

        with pytest.raises(ValidationError):
            DataValidator.validate_index_sorted(df, raise_on_error=True)
