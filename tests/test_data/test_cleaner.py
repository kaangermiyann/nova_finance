"""Tests for DataCleaner."""
import pytest
import pandas as pd
import numpy as np
from src.data.processors.cleaner import DataCleaner


class TestRemoveDuplicates:
    """Test suite for remove_duplicates function."""

    def test_remove_duplicates_basic(self, sample_stock_data):
        """Test basic duplicate removal."""
        # Add duplicate row
        df_with_dups = pd.concat([sample_stock_data, sample_stock_data.iloc[[0]]])
        assert len(df_with_dups) == len(sample_stock_data) + 1

        result = DataCleaner.remove_duplicates(df_with_dups)

        assert len(result) == len(sample_stock_data)

    def test_remove_duplicates_keep_first(self, sample_stock_data):
        """Test keeping first occurrence of duplicates."""
        df = sample_stock_data.copy()
        df.loc[df.index[0], "Close"] = 999.0
        df_with_dups = pd.concat([df, sample_stock_data.iloc[[0]]])

        result = DataCleaner.remove_duplicates(df_with_dups, keep="first")

        # First row should have modified value
        assert result.iloc[0]["Close"] == 999.0

    def test_remove_duplicates_keep_last(self, sample_stock_data):
        """Test keeping last occurrence of duplicates."""
        df = sample_stock_data.copy()
        modified_row = sample_stock_data.iloc[[0]].copy()
        modified_row.loc[modified_row.index[0], "Close"] = 999.0
        df_with_dups = pd.concat([df, modified_row])

        result = DataCleaner.remove_duplicates(df_with_dups, keep="last")

        # Should keep last occurrence with modified value
        assert (result["Close"] == 999.0).any()

    def test_remove_duplicates_drop_all(self, sample_stock_data):
        """Test dropping all duplicates."""
        # Create duplicates
        df_with_dups = pd.concat([sample_stock_data, sample_stock_data.iloc[[0]]])

        result = DataCleaner.remove_duplicates(df_with_dups, keep=False)

        # Both duplicates should be removed
        assert len(result) == len(sample_stock_data) - 1

    def test_remove_duplicates_subset_columns(self, sample_stock_data):
        """Test duplicate removal based on subset of columns."""
        df = sample_stock_data.copy()
        df["Symbol"] = "AAPL"

        # Add row with same date but different OHLCV
        duplicate_date_row = df.iloc[[0]].copy()
        duplicate_date_row.loc[duplicate_date_row.index[0], "Close"] = 999.0
        df_with_dups = pd.concat([df, duplicate_date_row])

        # Remove duplicates based only on index (date)
        result = DataCleaner.remove_duplicates(df_with_dups, subset=None)

        assert len(result) < len(df_with_dups)

    def test_remove_duplicates_no_duplicates(self, sample_stock_data):
        """Test with DataFrame having no duplicates."""
        result = DataCleaner.remove_duplicates(sample_stock_data)

        assert len(result) == len(sample_stock_data)

    def test_remove_duplicates_empty_dataframe(self):
        """Test with empty DataFrame."""
        df = pd.DataFrame()

        with pytest.raises(ValueError, match="cannot be None or empty"):
            DataCleaner.remove_duplicates(df)

    def test_remove_duplicates_none_dataframe(self):
        """Test with None DataFrame."""
        with pytest.raises(ValueError, match="cannot be None or empty"):
            DataCleaner.remove_duplicates(None)


class TestHandleMissingValues:
    """Test suite for handle_missing_values function."""

    def test_handle_missing_drop_strategy(self, sample_stock_data_with_nulls):
        """Test drop strategy for missing values."""
        result = DataCleaner.handle_missing_values(
            sample_stock_data_with_nulls,
            strategy="drop"
        )

        assert len(result) < len(sample_stock_data_with_nulls)
        assert result.isnull().sum().sum() == 0

    def test_handle_missing_ffill_strategy(self, sample_stock_data_with_nulls):
        """Test forward fill strategy."""
        result = DataCleaner.handle_missing_values(
            sample_stock_data_with_nulls,
            strategy="ffill"
        )

        # Should fill NaN in row 1 with value from row 0
        assert result.iloc[1]["Open"] == sample_stock_data_with_nulls.iloc[0]["Open"]

    def test_handle_missing_bfill_strategy(self):
        """Test backward fill strategy."""
        df = pd.DataFrame({
            "Open": [np.nan, 102.0, 103.0],
            "Close": [100.0, 101.0, 102.0]
        })

        result = DataCleaner.handle_missing_values(df, strategy="bfill")

        # First row NaN should be filled with second row value
        assert result.iloc[0]["Open"] == 102.0

    def test_handle_missing_interpolate_strategy(self):
        """Test linear interpolation strategy."""
        df = pd.DataFrame({
            "Open": [100.0, np.nan, 104.0],
            "Close": [100.0, 101.0, 102.0]
        })

        result = DataCleaner.handle_missing_values(df, strategy="interpolate")

        # Middle value should be interpolated
        assert result.iloc[1]["Open"] == 102.0

    def test_handle_missing_mean_strategy(self):
        """Test mean fill strategy."""
        df = pd.DataFrame({
            "Open": [100.0, np.nan, 104.0],
            "Close": [100.0, 101.0, 102.0]
        })

        result = DataCleaner.handle_missing_values(df, strategy="mean")

        # NaN should be filled with mean of 100 and 104
        assert result.iloc[1]["Open"] == 102.0

    def test_handle_missing_zero_strategy(self):
        """Test zero fill strategy."""
        df = pd.DataFrame({
            "Open": [100.0, np.nan, 104.0],
            "Close": [100.0, 101.0, 102.0]
        })

        result = DataCleaner.handle_missing_values(df, strategy="zero")

        assert result.iloc[1]["Open"] == 0.0

    def test_handle_missing_specific_columns(self, sample_stock_data_with_nulls):
        """Test handling missing values in specific columns only."""
        result = DataCleaner.handle_missing_values(
            sample_stock_data_with_nulls,
            strategy="zero",
            columns=["Open"]
        )

        # Only Open should be filled with zero
        assert result.iloc[1]["Open"] == 0.0
        # Other columns should remain unchanged

    def test_handle_missing_threshold(self):
        """Test drop strategy with threshold."""
        df = pd.DataFrame({
            "A": [1, np.nan, 3, 4],
            "B": [np.nan, np.nan, 3, 4],
            "C": [1, 2, 3, 4]
        })

        # Keep rows with at least 66% non-null values
        result = DataCleaner.handle_missing_values(df, strategy="drop", threshold=0.66)

        # Row 0 has 66% non-null (2/3), row 1 has 33% (1/3)
        # Only row 1 should be dropped
        assert len(result) == 3

    def test_handle_missing_invalid_strategy(self, sample_stock_data):
        """Test with invalid strategy."""
        with pytest.raises(ValueError, match="Invalid strategy"):
            DataCleaner.handle_missing_values(sample_stock_data, strategy="invalid")

    def test_handle_missing_empty_dataframe(self):
        """Test with empty DataFrame."""
        with pytest.raises(ValueError, match="cannot be None or empty"):
            DataCleaner.handle_missing_values(pd.DataFrame(), strategy="drop")

    def test_handle_missing_none_dataframe(self):
        """Test with None DataFrame."""
        with pytest.raises(ValueError, match="cannot be None or empty"):
            DataCleaner.handle_missing_values(None, strategy="drop")


class TestRemoveOutliers:
    """Test suite for remove_outliers function."""

    def test_remove_outliers_iqr_method(self):
        """Test IQR method for outlier removal."""
        df = pd.DataFrame({
            "Price": [100, 101, 102, 103, 104, 1000],  # 1000 is outlier
            "Volume": [1000, 1100, 1200, 1300, 1400, 1500]
        })

        result = DataCleaner.remove_outliers(df, columns=["Price"], method="iqr")

        assert len(result) < len(df)
        assert 1000 not in result["Price"].values

    def test_remove_outliers_zscore_method(self):
        """Test Z-score method for outlier removal."""
        df = pd.DataFrame({
            "Price": [100, 101, 102, 103, 104, 1000],  # 1000 is outlier
            "Volume": [1000, 1100, 1200, 1300, 1400, 1500]
        })

        result = DataCleaner.remove_outliers(
            df,
            columns=["Price"],
            method="zscore",
            threshold=3.0
        )

        assert len(result) < len(df)

    def test_remove_outliers_multiple_columns(self):
        """Test outlier removal from multiple columns."""
        df = pd.DataFrame({
            "Price": [100, 101, 102, 103, 104, 1000],
            "Volume": [1000, 1100, 1200, 1300, 1400, 999999]  # Outlier in Volume
        })

        result = DataCleaner.remove_outliers(
            df,
            columns=["Price", "Volume"],
            method="iqr"
        )

        # Both rows with outliers should be removed
        assert len(result) < len(df)

    def test_remove_outliers_auto_select_numeric(self):
        """Test automatic selection of numeric columns."""
        df = pd.DataFrame({
            "Price": [100, 101, 102, 103, 104, 1000],
            "Symbol": ["A", "A", "A", "A", "A", "A"],  # Non-numeric
            "Volume": [1000, 1100, 1200, 1300, 1400, 1500]
        })

        result = DataCleaner.remove_outliers(df, columns=None, method="iqr")

        # Should only process numeric columns
        assert "Symbol" in result.columns

    def test_remove_outliers_custom_threshold(self):
        """Test with custom IQR threshold."""
        df = pd.DataFrame({
            "Price": [100, 101, 102, 103, 104, 110],  # 110 might be outlier with strict threshold
        })

        # Strict threshold
        result_strict = DataCleaner.remove_outliers(
            df,
            columns=["Price"],
            method="iqr",
            threshold=0.5
        )

        # Lenient threshold
        result_lenient = DataCleaner.remove_outliers(
            df,
            columns=["Price"],
            method="iqr",
            threshold=3.0
        )

        # Strict should remove more rows
        assert len(result_strict) <= len(result_lenient)

    def test_remove_outliers_no_outliers(self, sample_stock_data):
        """Test with data having no outliers."""
        result = DataCleaner.remove_outliers(sample_stock_data, method="iqr")

        assert len(result) == len(sample_stock_data)

    def test_remove_outliers_invalid_method(self, sample_stock_data):
        """Test with invalid method."""
        with pytest.raises(ValueError, match="Invalid method"):
            DataCleaner.remove_outliers(sample_stock_data, method="invalid")

    def test_remove_outliers_non_numeric_column(self, sample_stock_data):
        """Test with non-numeric column."""
        df = sample_stock_data.copy()
        df["Symbol"] = "AAPL"

        with pytest.raises(ValueError, match="is not numeric"):
            DataCleaner.remove_outliers(df, columns=["Symbol"], method="iqr")

    def test_remove_outliers_missing_column(self, sample_stock_data):
        """Test with non-existent column."""
        with pytest.raises(ValueError, match="not found"):
            DataCleaner.remove_outliers(
                sample_stock_data,
                columns=["NonExistent"],
                method="iqr"
            )

    def test_remove_outliers_empty_dataframe(self):
        """Test with empty DataFrame."""
        with pytest.raises(ValueError, match="cannot be None or empty"):
            DataCleaner.remove_outliers(pd.DataFrame(), method="iqr")


class TestCleanStockData:
    """Test suite for clean_stock_data pipeline."""

    def test_clean_stock_data_full_pipeline(self):
        """Test complete cleaning pipeline."""
        # Create dirty data
        df = pd.DataFrame({
            "Open": [100, 101, 102, 100, np.nan, 1000],  # Duplicate, NaN, outlier
            "High": [105, 106, 107, 105, 108, 1100],
            "Low": [95, 96, 97, 95, 94, 900],
            "Close": [102, 103, 104, 102, 103, 1050],
            "Volume": [1000, 1100, 1200, 1000, 1300, 1400],
        })

        result = DataCleaner.clean_stock_data(
            df,
            remove_dups=True,
            handle_missing=True,
            missing_strategy="ffill",
            remove_outliers=True,
            outlier_method="iqr",
            outlier_threshold=1.5
        )

        # Should have removed duplicates, handled NaN, removed outliers
        assert len(result) < len(df)
        assert result.isnull().sum().sum() == 0

    def test_clean_stock_data_only_duplicates(self):
        """Test pipeline with only duplicate removal."""
        df = pd.DataFrame({
            "Open": [100, 101, 100],  # Duplicate
            "Close": [102, 103, 102],
        })

        result = DataCleaner.clean_stock_data(
            df,
            remove_dups=True,
            handle_missing=False,
            remove_outliers=False
        )

        assert len(result) == 2

    def test_clean_stock_data_only_missing(self):
        """Test pipeline with only missing value handling."""
        df = pd.DataFrame({
            "Open": [100, np.nan, 102],
            "Close": [102, 103, 104],
        })

        result = DataCleaner.clean_stock_data(
            df,
            remove_dups=False,
            handle_missing=True,
            missing_strategy="ffill",
            remove_outliers=False
        )

        assert result.isnull().sum().sum() == 0

    def test_clean_stock_data_only_outliers(self):
        """Test pipeline with only outlier removal."""
        df = pd.DataFrame({
            "Open": [100, 101, 102, 1000],  # Outlier
            "High": [105, 106, 107, 1100],
            "Low": [95, 96, 97, 900],
            "Close": [102, 103, 104, 1050],
            "Volume": [1000, 1100, 1200, 1300],
        })

        result = DataCleaner.clean_stock_data(
            df,
            remove_dups=False,
            handle_missing=False,
            remove_outliers=True
        )

        assert len(result) < len(df)

    def test_clean_stock_data_no_operations(self, sample_stock_data):
        """Test pipeline with all operations disabled."""
        result = DataCleaner.clean_stock_data(
            sample_stock_data,
            remove_dups=False,
            handle_missing=False,
            remove_outliers=False
        )

        assert len(result) == len(sample_stock_data)

    def test_clean_stock_data_empty_dataframe(self):
        """Test with empty DataFrame."""
        with pytest.raises(ValueError, match="cannot be None or empty"):
            DataCleaner.clean_stock_data(pd.DataFrame())

    def test_clean_stock_data_preserves_non_ohlcv_columns(self):
        """Test that non-OHLCV columns are preserved."""
        df = pd.DataFrame({
            "Open": [100, 101, 102],
            "High": [105, 106, 107],
            "Low": [95, 96, 97],
            "Close": [102, 103, 104],
            "Volume": [1000, 1100, 1200],
            "Symbol": ["AAPL", "AAPL", "AAPL"],
        })

        result = DataCleaner.clean_stock_data(df, remove_outliers=True)

        assert "Symbol" in result.columns
