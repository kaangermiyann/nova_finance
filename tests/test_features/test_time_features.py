"""Unit tests for TimeFeatures class.

Tests all time-based features including:
- Calendar features (day, month, quarter, year)
- Cyclical features (sin/cos encoding)
- Date markers (month/quarter start/end)
- Lagged features
- Difference and percentage change features
- Rolling window features
- Market-specific features (returns, volatility, momentum)
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.features.time_features import TimeFeatures


class TestCalendarFeatures:
    """Test calendar-based features."""

    def test_add_calendar_features_default(self, sample_stock_data):
        """Test calendar features with default settings."""
        df = TimeFeatures.add_calendar_features(sample_stock_data)

        assert "DayOfWeek" in df.columns
        assert "DayName" in df.columns
        assert "Month" in df.columns
        assert "MonthName" in df.columns
        assert "Quarter" in df.columns
        assert "Year" in df.columns
        assert "WeekOfYear" in df.columns

    def test_day_of_week_range(self, sample_stock_data):
        """Test DayOfWeek is in valid range (0-6)."""
        df = TimeFeatures.add_calendar_features(sample_stock_data)

        assert (df["DayOfWeek"] >= 0).all()
        assert (df["DayOfWeek"] <= 6).all()

    def test_month_range(self, sample_stock_data):
        """Test Month is in valid range (1-12)."""
        df = TimeFeatures.add_calendar_features(sample_stock_data)

        assert (df["Month"] >= 1).all()
        assert (df["Month"] <= 12).all()

    def test_quarter_range(self, sample_stock_data):
        """Test Quarter is in valid range (1-4)."""
        df = TimeFeatures.add_calendar_features(sample_stock_data)

        assert (df["Quarter"] >= 1).all()
        assert (df["Quarter"] <= 4).all()

    def test_calendar_features_selective(self, sample_stock_data):
        """Test selective calendar features."""
        df = TimeFeatures.add_calendar_features(
            sample_stock_data,
            include_day=True,
            include_month=False,
            include_quarter=False,
            include_year=False,
            include_week=False
        )

        assert "DayOfWeek" in df.columns
        assert "Month" not in df.columns
        assert "Quarter" not in df.columns

    def test_calendar_requires_datetime_index(self):
        """Test that calendar features require DateTimeIndex."""
        df = pd.DataFrame({"Close": [100, 101, 102]})

        with pytest.raises(ValueError, match="must have DateTimeIndex"):
            TimeFeatures.add_calendar_features(df)


class TestCyclicalFeatures:
    """Test cyclical features (sin/cos encoding)."""

    def test_add_cyclical_features_default(self, sample_stock_data):
        """Test cyclical features with default settings."""
        df = TimeFeatures.add_cyclical_features(sample_stock_data)

        assert "DayOfWeek_sin" in df.columns
        assert "DayOfWeek_cos" in df.columns
        assert "Month_sin" in df.columns
        assert "Month_cos" in df.columns

    def test_cyclical_values_range(self, sample_stock_data):
        """Test cyclical values are in valid range [-1, 1]."""
        df = TimeFeatures.add_cyclical_features(sample_stock_data)

        for col in ["DayOfWeek_sin", "DayOfWeek_cos", "Month_sin", "Month_cos"]:
            assert (df[col] >= -1).all()
            assert (df[col] <= 1).all()

    def test_cyclical_quarter_encoding(self, sample_stock_data):
        """Test quarter cyclical encoding."""
        df = TimeFeatures.add_cyclical_features(sample_stock_data, periods=['quarter'])

        assert "Quarter_sin" in df.columns
        assert "Quarter_cos" in df.columns

    def test_cyclical_custom_periods(self, sample_stock_data):
        """Test custom periods selection."""
        df = TimeFeatures.add_cyclical_features(
            sample_stock_data,
            periods=['day']
        )

        assert "DayOfWeek_sin" in df.columns
        assert "Month_sin" not in df.columns

    def test_cyclical_requires_datetime_index(self):
        """Test that cyclical features require DateTimeIndex."""
        df = pd.DataFrame({"Close": [100, 101, 102]})

        with pytest.raises(ValueError, match="must have DateTimeIndex"):
            TimeFeatures.add_cyclical_features(df)

    def test_cyclical_sin_cos_relationship(self, sample_stock_data):
        """Test that sin^2 + cos^2 = 1 for cyclical features."""
        df = TimeFeatures.add_cyclical_features(sample_stock_data)

        # Test for day of week
        sum_squares = df["DayOfWeek_sin"]**2 + df["DayOfWeek_cos"]**2
        np.testing.assert_array_almost_equal(sum_squares, np.ones(len(df)), decimal=10)


class TestDateMarkers:
    """Test date markers."""

    def test_add_date_markers_default(self, sample_stock_data):
        """Test date markers with default settings."""
        df = TimeFeatures.add_date_markers(sample_stock_data)

        assert "IsMonthStart" in df.columns
        assert "IsMonthEnd" in df.columns
        assert "IsQuarterStart" in df.columns
        assert "IsQuarterEnd" in df.columns
        assert "IsYearStart" in df.columns
        assert "IsYearEnd" in df.columns

    def test_date_markers_are_binary(self, sample_stock_data):
        """Test date markers are binary (0 or 1)."""
        df = TimeFeatures.add_date_markers(sample_stock_data)

        binary_cols = [
            "IsMonthStart", "IsMonthEnd",
            "IsQuarterStart", "IsQuarterEnd",
            "IsYearStart", "IsYearEnd"
        ]

        for col in binary_cols:
            assert df[col].isin([0, 1]).all()

    def test_month_start_detection(self):
        """Test month start is correctly detected."""
        dates = pd.date_range(start="2024-01-01", periods=5, freq="D")
        df = pd.DataFrame({"Close": [100] * 5}, index=dates)

        df = TimeFeatures.add_date_markers(df)

        # First day should be month start
        assert df["IsMonthStart"].iloc[0] == 1
        assert df["IsMonthStart"].iloc[1:].sum() == 0

    def test_selective_markers(self, sample_stock_data):
        """Test selective date markers."""
        df = TimeFeatures.add_date_markers(
            sample_stock_data,
            include_month_markers=True,
            include_quarter_markers=False,
            include_year_markers=False
        )

        assert "IsMonthStart" in df.columns
        assert "IsQuarterStart" not in df.columns


class TestLaggedFeatures:
    """Test lagged features."""

    def test_add_lagged_features_default(self, sample_stock_data):
        """Test lagged features with default settings."""
        df = TimeFeatures.add_lagged_features(sample_stock_data)

        assert "Close_lag_1" in df.columns
        assert "Close_lag_2" in df.columns
        assert "Close_lag_3" in df.columns
        assert "Close_lag_5" in df.columns
        assert "Close_lag_10" in df.columns

    def test_lag_1_correctness(self, sample_stock_data):
        """Test lag 1 shifts values correctly."""
        df = TimeFeatures.add_lagged_features(sample_stock_data, lags=[1])

        # lag_1 at position i should equal Close at position i-1
        assert df["Close_lag_1"].iloc[1] == df["Close"].iloc[0]
        assert df["Close_lag_1"].iloc[2] == df["Close"].iloc[1]

    def test_lag_creates_nans(self, sample_stock_data):
        """Test that lags create NaN values at the beginning."""
        df = TimeFeatures.add_lagged_features(sample_stock_data, lags=[5])

        # First 5 values should be NaN
        assert df["Close_lag_5"].iloc[:5].isna().all()
        assert not df["Close_lag_5"].iloc[5:].isna().all()

    def test_custom_columns(self, sample_stock_data):
        """Test lagged features on custom columns."""
        df = TimeFeatures.add_lagged_features(
            sample_stock_data,
            columns=['High', 'Low'],
            lags=[1, 2]
        )

        assert "High_lag_1" in df.columns
        assert "Low_lag_1" in df.columns
        assert "High_lag_2" in df.columns
        assert "Low_lag_2" in df.columns

    def test_missing_column_warning(self, sample_stock_data, caplog):
        """Test warning when column doesn't exist."""
        df = TimeFeatures.add_lagged_features(
            sample_stock_data,
            columns=['NonExistentColumn'],
            lags=[1]
        )

        # Should log warning
        assert "NonExistentColumn" in caplog.text or len(df.columns) == len(sample_stock_data.columns)


class TestDifferenceFeatures:
    """Test difference features."""

    def test_add_diff_features_default(self, sample_stock_data):
        """Test difference features with default settings."""
        df = TimeFeatures.add_diff_features(sample_stock_data)

        assert "Close_diff_1" in df.columns
        assert "Close_diff_5" in df.columns
        assert "Close_diff_10" in df.columns

    def test_diff_1_correctness(self):
        """Test diff 1 calculates correctly."""
        dates = pd.date_range(start="2024-01-01", periods=5, freq="D")
        df = pd.DataFrame({"Close": [100, 102, 101, 105, 103]}, index=dates)

        df = TimeFeatures.add_diff_features(df, periods=[1])

        # diff_1 should be current - previous
        expected = [np.nan, 2, -1, 4, -2]
        np.testing.assert_array_almost_equal(df["Close_diff_1"], expected)


class TestPercentageChangeFeatures:
    """Test percentage change features."""

    def test_add_pct_change_features_default(self, sample_stock_data):
        """Test percentage change with default settings."""
        df = TimeFeatures.add_pct_change_features(sample_stock_data)

        assert "Close_pct_change_1" in df.columns
        assert "Close_pct_change_5" in df.columns

    def test_pct_change_correctness(self):
        """Test percentage change calculation."""
        dates = pd.date_range(start="2024-01-01", periods=3, freq="D")
        df = pd.DataFrame({"Close": [100, 110, 99]}, index=dates)

        df = TimeFeatures.add_pct_change_features(df, periods=[1])

        # pct_change_1: (110-100)/100 * 100 = 10%, (99-110)/110 * 100 = -10%
        assert np.isnan(df["Close_pct_change_1"].iloc[0])
        assert abs(df["Close_pct_change_1"].iloc[1] - 10.0) < 0.01
        assert abs(df["Close_pct_change_1"].iloc[2] - (-10.0)) < 0.01


class TestRollingFeatures:
    """Test rolling window features."""

    def test_add_rolling_mean_default(self, sample_stock_data):
        """Test rolling mean with default settings."""
        df = TimeFeatures.add_rolling_mean(sample_stock_data)

        assert "Close_rolling_mean_5" in df.columns
        assert "Close_rolling_mean_10" in df.columns
        assert "Close_rolling_mean_20" in df.columns

    def test_rolling_mean_correctness(self):
        """Test rolling mean calculation."""
        dates = pd.date_range(start="2024-01-01", periods=6, freq="D")
        df = pd.DataFrame({"Close": [10, 20, 30, 40, 50, 60]}, index=dates)

        df = TimeFeatures.add_rolling_mean(df, windows=[3])

        # First 2 should be NaN, then 20, 30, 40, 50
        assert np.isnan(df["Close_rolling_mean_3"].iloc[0])
        assert np.isnan(df["Close_rolling_mean_3"].iloc[1])
        assert df["Close_rolling_mean_3"].iloc[2] == 20.0  # (10+20+30)/3
        assert df["Close_rolling_mean_3"].iloc[3] == 30.0  # (20+30+40)/3

    def test_add_rolling_std(self, sample_stock_data):
        """Test rolling standard deviation."""
        df = TimeFeatures.add_rolling_std(sample_stock_data)

        assert "Close_rolling_std_5" in df.columns
        assert "Close_rolling_std_10" in df.columns

        # Std should be non-negative
        valid_std = df["Close_rolling_std_5"].dropna()
        assert (valid_std >= 0).all()

    def test_add_rolling_min_max(self, sample_stock_data):
        """Test rolling min and max."""
        df = TimeFeatures.add_rolling_min_max(sample_stock_data, windows=[5])

        assert "Close_rolling_min_5" in df.columns
        assert "Close_rolling_max_5" in df.columns

        # Max should be >= Min
        valid_data = df.dropna()
        assert (valid_data["Close_rolling_max_5"] >= valid_data["Close_rolling_min_5"]).all()


class TestMarketFeatures:
    """Test market-specific features."""

    def test_add_returns_features(self, sample_stock_data):
        """Test return features (log returns)."""
        df = TimeFeatures.add_returns_features(sample_stock_data, periods=[1, 5])

        assert "Returns_1" in df.columns
        assert "Returns_5" in df.columns

    def test_returns_calculation(self):
        """Test returns calculation correctness."""
        dates = pd.date_range(start="2024-01-01", periods=3, freq="D")
        df = pd.DataFrame({"Close": [100, 110, 105]}, index=dates)

        df = TimeFeatures.add_returns_features(df, periods=[1])

        # Returns_1 = log(110/100) at index 1
        expected_return = np.log(110/100)
        assert abs(df["Returns_1"].iloc[1] - expected_return) < 0.0001

    def test_add_volatility_features(self, sample_stock_data):
        """Test volatility features."""
        df = TimeFeatures.add_volatility_features(sample_stock_data, windows=[5, 10])

        assert "Volatility_5" in df.columns
        assert "Volatility_10" in df.columns

        # Volatility should be non-negative
        valid_vol = df["Volatility_5"].dropna()
        assert (valid_vol >= 0).all()

    def test_add_price_momentum(self, sample_stock_data):
        """Test price momentum features."""
        df = TimeFeatures.add_price_momentum(sample_stock_data, windows=[5])

        assert "Momentum_5" in df.columns

    def test_momentum_calculation(self):
        """Test momentum calculation correctness."""
        dates = pd.date_range(start="2024-01-01", periods=6, freq="D")
        df = pd.DataFrame({"Close": [100, 100, 100, 100, 100, 110]}, index=dates)

        df = TimeFeatures.add_price_momentum(df, windows=[5])

        # Momentum_5 at index 5: (110/100) - 1 = 0.1
        assert abs(df["Momentum_5"].iloc[5] - 0.1) < 0.0001


class TestMasterFunction:
    """Test add_all_time_features master function."""

    def test_add_all_default(self, sample_stock_data):
        """Test adding all features with default settings."""
        df = TimeFeatures.add_all_time_features(sample_stock_data)

        initial_cols = len(sample_stock_data.columns)
        added_cols = len(df.columns) - initial_cols

        # Should add many columns
        assert added_cols > 30

        # Check presence of different categories
        assert "DayOfWeek" in df.columns  # Calendar
        assert "Month_sin" in df.columns  # Cyclical
        assert "IsMonthStart" in df.columns  # Markers
        assert "Close_lag_1" in df.columns  # Lags
        assert "Close_diff_1" in df.columns  # Diffs
        assert "Close_pct_change_1" in df.columns  # Pct changes
        assert "Close_rolling_mean_5" in df.columns  # Rolling
        assert "Returns_1" in df.columns  # Returns
        assert "Volatility_5" in df.columns  # Volatility
        assert "Momentum_5" in df.columns  # Momentum

    def test_add_all_selective(self, sample_stock_data):
        """Test selective feature addition."""
        df = TimeFeatures.add_all_time_features(
            sample_stock_data,
            include_calendar=True,
            include_cyclical=False,
            include_markers=False,
            include_lags=False,
            include_diffs=False,
            include_pct_changes=False,
            include_rolling=False,
            include_returns=False,
            include_volatility=False,
            include_momentum=False
        )

        # Only calendar features should be added
        assert "DayOfWeek" in df.columns
        assert "Month_sin" not in df.columns
        assert "Close_lag_1" not in df.columns

    def test_add_all_custom_parameters(self, sample_stock_data):
        """Test custom lag and window parameters."""
        df = TimeFeatures.add_all_time_features(
            sample_stock_data,
            lag_periods=[1, 7],
            rolling_windows=[7, 14]
        )

        assert "Close_lag_1" in df.columns
        assert "Close_lag_7" in df.columns
        assert "Close_rolling_mean_7" in df.columns
        assert "Close_rolling_mean_14" in df.columns

    def test_add_all_preserves_original(self, sample_stock_data):
        """Test that original data is preserved."""
        original_cols = sample_stock_data.columns.tolist()
        df = TimeFeatures.add_all_time_features(sample_stock_data)

        # Original columns should still exist
        for col in original_cols:
            assert col in df.columns

        # Original data should be unchanged
        for col in original_cols:
            pd.testing.assert_series_equal(
                df[col],
                sample_stock_data[col],
                check_names=False
            )


class TestUtilityFunctions:
    """Test utility functions."""

    def test_get_available_features(self):
        """Test get_available_features returns correct structure."""
        features = TimeFeatures.get_available_features()

        assert isinstance(features, dict)
        assert "Calendar Features" in features
        assert "Cyclical Features" in features
        assert "Date Markers" in features
        assert "Lagged Features" in features
        assert "Market Features" in features


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_single_row(self):
        """Test with single row DataFrame."""
        dates = pd.date_range(start="2024-01-01", periods=1, freq="D")
        df = pd.DataFrame({"Close": [100.0]}, index=dates)

        result = TimeFeatures.add_lagged_features(df, lags=[1])
        assert "Close_lag_1" in result.columns
        assert result["Close_lag_1"].isna().all()

    def test_missing_close_column(self):
        """Test error when Close column missing for market features."""
        dates = pd.date_range(start="2024-01-01", periods=10, freq="D")
        df = pd.DataFrame({"Price": [100] * 10}, index=dates)

        with pytest.raises(ValueError, match="must have 'Close' column"):
            TimeFeatures.add_returns_features(df)

    def test_non_datetime_index_error(self):
        """Test error for non-datetime index."""
        df = pd.DataFrame({"Close": [100, 101, 102]})

        with pytest.raises(ValueError, match="must have DateTimeIndex"):
            TimeFeatures.add_calendar_features(df)


class TestDataImmutability:
    """Test that functions don't modify input data."""

    def test_calendar_immutability(self, sample_stock_data):
        """Test calendar features don't modify original."""
        original = sample_stock_data.copy()
        TimeFeatures.add_calendar_features(sample_stock_data)

        pd.testing.assert_frame_equal(sample_stock_data, original)

    def test_all_features_immutability(self, sample_stock_data):
        """Test all features don't modify original."""
        original = sample_stock_data.copy()
        TimeFeatures.add_all_time_features(sample_stock_data)

        pd.testing.assert_frame_equal(sample_stock_data, original)


class TestIntegration:
    """Integration tests."""

    def test_chained_features(self, sample_stock_data):
        """Test chaining multiple feature calls."""
        df = sample_stock_data.copy()
        df = TimeFeatures.add_calendar_features(df)
        df = TimeFeatures.add_lagged_features(df)
        df = TimeFeatures.add_rolling_mean(df)

        assert "DayOfWeek" in df.columns
        assert "Close_lag_1" in df.columns
        assert "Close_rolling_mean_5" in df.columns

    def test_with_technical_indicators(self, sample_stock_data):
        """Test time features work with technical indicators."""
        from src.features.technical_indicators import TechnicalIndicators

        df = sample_stock_data.copy()
        df = TimeFeatures.add_all_time_features(df, include_rolling=False)
        df = TechnicalIndicators.add_sma(df)

        # Both time and technical features should exist
        assert "DayOfWeek" in df.columns
        assert "SMA_20" in df.columns
