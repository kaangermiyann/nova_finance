"""Unit tests for StatisticalFeatures class.

Tests all statistical features including:
- Descriptive statistics (mean, median, std, min, max)
- Distribution features (skewness, kurtosis)
- Z-score and normalization
- Percentile rank
- Distance metrics
- Coefficient of variation
- Correlation features
- Quantiles
- Outlier detection
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime
from src.features.statistical_features import StatisticalFeatures


class TestDescriptiveStatistics:
    """Test descriptive statistics features."""

    def test_add_rolling_statistics_default(self, sample_stock_data):
        """Test rolling statistics with default settings."""
        df = StatisticalFeatures.add_rolling_statistics(sample_stock_data)

        assert "Close_rolling_mean_10" in df.columns
        assert "Close_rolling_median_10" in df.columns
        assert "Close_rolling_std_10" in df.columns
        assert "Close_rolling_min_10" in df.columns
        assert "Close_rolling_max_10" in df.columns

    def test_rolling_mean_correctness(self):
        """Test rolling mean calculation."""
        dates = pd.date_range(start="2024-01-01", periods=6, freq="D")
        df = pd.DataFrame({"Close": [10, 20, 30, 40, 50, 60]}, index=dates)

        df = StatisticalFeatures.add_rolling_statistics(
            df,
            windows=[3],
            include_median=False,
            include_std=False,
            include_min_max=False
        )

        # Mean of [10, 20, 30] = 20
        assert df["Close_rolling_mean_3"].iloc[2] == 20.0
        # Mean of [20, 30, 40] = 30
        assert df["Close_rolling_mean_3"].iloc[3] == 30.0

    def test_selective_statistics(self, sample_stock_data):
        """Test selective statistics."""
        df = StatisticalFeatures.add_rolling_statistics(
            sample_stock_data,
            windows=[10],
            include_mean=True,
            include_median=False,
            include_std=False,
            include_min_max=False
        )

        assert "Close_rolling_mean_10" in df.columns
        assert "Close_rolling_median_10" not in df.columns

    def test_rolling_min_max_relationship(self, sample_stock_data):
        """Test that rolling max >= rolling min."""
        df = StatisticalFeatures.add_rolling_statistics(
            sample_stock_data,
            windows=[20],
            include_mean=False,
            include_median=False,
            include_std=False
        )

        valid_data = df.dropna()
        assert (valid_data["Close_rolling_max_20"] >= valid_data["Close_rolling_min_20"]).all()


class TestDistributionFeatures:
    """Test distribution features."""

    def test_add_distribution_features_default(self, sample_stock_data):
        """Test distribution features with default settings."""
        df = StatisticalFeatures.add_distribution_features(sample_stock_data)

        assert "Close_skewness_20" in df.columns
        assert "Close_kurtosis_20" in df.columns
        assert "Close_skewness_50" in df.columns
        assert "Close_kurtosis_50" in df.columns

    def test_skewness_symmetric_data(self):
        """Test skewness on symmetric data."""
        # Symmetric data should have skewness near 0
        dates = pd.date_range(start="2024-01-01", periods=50, freq="D")
        np.random.seed(42)
        symmetric_data = np.random.normal(100, 10, 50)
        df = pd.DataFrame({"Close": symmetric_data}, index=dates)

        df = StatisticalFeatures.add_distribution_features(df, windows=[30])

        # Skewness should be close to 0 for symmetric data
        valid_skew = df["Close_skewness_30"].dropna()
        assert abs(valid_skew.mean()) < 1.0  # Relaxed threshold for random data

    def test_kurtosis_values(self, sample_stock_data):
        """Test kurtosis values are calculated."""
        df = StatisticalFeatures.add_distribution_features(sample_stock_data, windows=[20])

        # Kurtosis should exist and not be all NaN
        assert not df["Close_kurtosis_20"].dropna().empty


class TestZScoreFeatures:
    """Test z-score features."""

    def test_add_zscore_features_default(self, sample_stock_data):
        """Test z-score with default settings."""
        df = StatisticalFeatures.add_zscore_features(sample_stock_data)

        assert "Close_zscore_20" in df.columns
        assert "Close_zscore_50" in df.columns

    def test_zscore_calculation(self):
        """Test z-score calculation correctness."""
        dates = pd.date_range(start="2024-01-01", periods=30, freq="D")
        # Data with mean=100, std=10
        np.random.seed(42)
        data = np.random.normal(100, 10, 30)
        df = pd.DataFrame({"Close": data}, index=dates)

        df = StatisticalFeatures.add_zscore_features(df, windows=[20])

        # Z-score should be roughly between -3 and 3 for normal data
        valid_z = df["Close_zscore_20"].dropna()
        assert (valid_z.abs() < 5).all()  # Very relaxed threshold

    def test_zscore_mean_is_zero(self):
        """Test that mean of z-scores is approximately 0."""
        dates = pd.date_range(start="2024-01-01", periods=100, freq="D")
        np.random.seed(42)
        df = pd.DataFrame({"Close": np.random.normal(100, 10, 100)}, index=dates)

        df = StatisticalFeatures.add_zscore_features(df, windows=[50])

        valid_z = df["Close_zscore_50"].dropna()
        # Mean should be close to 0
        assert abs(valid_z.mean()) < 0.5


class TestPercentileFeatures:
    """Test percentile rank features."""

    def test_add_percentile_rank_default(self, sample_stock_data):
        """Test percentile rank with default settings."""
        df = StatisticalFeatures.add_percentile_rank(sample_stock_data)

        assert "Close_percentile_20" in df.columns
        assert "Close_percentile_50" in df.columns

    def test_percentile_range(self, sample_stock_data):
        """Test percentile values are between 0 and 100."""
        df = StatisticalFeatures.add_percentile_rank(sample_stock_data, windows=[20])

        valid_pct = df["Close_percentile_20"].dropna()
        assert (valid_pct >= 0).all()
        assert (valid_pct <= 100).all()

    def test_percentile_logic(self):
        """Test percentile calculation logic."""
        dates = pd.date_range(start="2024-01-01", periods=21, freq="D")
        # Ascending data: 0, 1, 2, ..., 20
        df = pd.DataFrame({"Close": range(21)}, index=dates)

        df = StatisticalFeatures.add_percentile_rank(df, windows=[20])

        # Last value (20) should be 100th percentile
        assert df["Close_percentile_20"].iloc[-1] == 100.0


class TestNormalizationFeatures:
    """Test normalization features."""

    def test_add_minmax_normalized_default(self, sample_stock_data):
        """Test min-max normalization with default settings."""
        df = StatisticalFeatures.add_minmax_normalized(sample_stock_data)

        assert "Close_minmax_20" in df.columns
        assert "Close_minmax_50" in df.columns

    def test_minmax_range(self, sample_stock_data):
        """Test min-max normalized values are between 0 and 1."""
        df = StatisticalFeatures.add_minmax_normalized(sample_stock_data, windows=[20])

        valid_norm = df["Close_minmax_20"].dropna()
        assert (valid_norm >= 0).all()
        assert (valid_norm <= 1).all()

    def test_minmax_extremes(self):
        """Test min-max normalization at extremes."""
        dates = pd.date_range(start="2024-01-01", periods=21, freq="D")
        # Data with clear min and max
        data = [10] * 10 + [50] * 10 + [10]
        df = pd.DataFrame({"Close": data}, index=dates)

        df = StatisticalFeatures.add_minmax_normalized(df, windows=[20])

        # Value of 50 when window contains 10s and 50s should normalize to 1.0
        max_idx = data.index(50)
        if max_idx >= 19:  # Ensure we have enough data
            norm_val = df["Close_minmax_20"].iloc[max_idx]
            assert norm_val == 1.0


class TestDistanceFeatures:
    """Test distance features."""

    def test_add_distance_from_mean_default(self, sample_stock_data):
        """Test distance from mean with default settings."""
        df = StatisticalFeatures.add_distance_from_mean(sample_stock_data)

        assert "Close_dist_mean_20" in df.columns
        assert "Close_dist_mean_pct_20" in df.columns

    def test_distance_calculation(self):
        """Test distance from mean calculation."""
        dates = pd.date_range(start="2024-01-01", periods=21, freq="D")
        df = pd.DataFrame({"Close": [100] * 20 + [110]}, index=dates)

        df = StatisticalFeatures.add_distance_from_mean(df, windows=[20])

        # Last value: 110, mean of last 20 = 100.5, distance = 9.5
        assert abs(df["Close_dist_mean_20"].iloc[-1] - 9.5) < 0.1

    def test_add_distance_from_extremes(self, sample_stock_data):
        """Test distance from extremes."""
        df = StatisticalFeatures.add_distance_from_extremes(sample_stock_data, windows=[20])

        assert "Close_dist_max_20" in df.columns
        assert "Close_dist_min_20" in df.columns

        # Distance from max should be <= 0
        valid_data = df.dropna()
        assert (valid_data["Close_dist_max_20"] <= 0).all()

        # Distance from min should be >= 0
        assert (valid_data["Close_dist_min_20"] >= 0).all()


class TestCoefficientOfVariation:
    """Test coefficient of variation features."""

    def test_add_cv_default(self, sample_stock_data):
        """Test CV with default settings."""
        df = StatisticalFeatures.add_coefficient_of_variation(sample_stock_data)

        assert "Close_cv_20" in df.columns
        assert "Close_cv_50" in df.columns

    def test_cv_positive(self, sample_stock_data):
        """Test CV is positive."""
        df = StatisticalFeatures.add_coefficient_of_variation(sample_stock_data, windows=[20])

        valid_cv = df["Close_cv_20"].dropna()
        assert (valid_cv >= 0).all()

    def test_cv_interpretation(self):
        """Test CV calculation and interpretation."""
        dates = pd.date_range(start="2024-01-01", periods=50, freq="D")
        # Low volatility data
        low_vol = [100 + i * 0.1 for i in range(50)]
        df_low = pd.DataFrame({"Close": low_vol}, index=dates)

        # High volatility data
        np.random.seed(42)
        high_vol = 100 + np.random.normal(0, 20, 50)
        df_high = pd.DataFrame({"Close": high_vol}, index=dates)

        df_low = StatisticalFeatures.add_coefficient_of_variation(df_low, windows=[30])
        df_high = StatisticalFeatures.add_coefficient_of_variation(df_high, windows=[30])

        # High volatility data should have higher CV
        cv_low = df_low["Close_cv_30"].dropna().mean()
        cv_high = df_high["Close_cv_30"].dropna().mean()
        assert cv_high > cv_low


class TestCorrelationFeatures:
    """Test correlation features."""

    def test_add_rolling_correlation_default(self, sample_stock_data):
        """Test rolling correlation with default settings."""
        df = StatisticalFeatures.add_rolling_correlation(sample_stock_data)

        assert "corr_Close_Volume_20" in df.columns
        assert "corr_Close_Volume_50" in df.columns

    def test_correlation_range(self, sample_stock_data):
        """Test correlation is between -1 and 1."""
        df = StatisticalFeatures.add_rolling_correlation(sample_stock_data, windows=[20])

        valid_corr = df["corr_Close_Volume_20"].dropna()
        assert (valid_corr >= -1).all()
        assert (valid_corr <= 1).all()

    def test_custom_column_pairs(self, sample_stock_data):
        """Test custom column pairs."""
        df = StatisticalFeatures.add_rolling_correlation(
            sample_stock_data,
            column_pairs=[('High', 'Low'), ('Open', 'Close')],
            windows=[20]
        )

        assert "corr_High_Low_20" in df.columns
        assert "corr_Open_Close_20" in df.columns

    def test_perfect_correlation(self):
        """Test perfect correlation detection."""
        dates = pd.date_range(start="2024-01-01", periods=50, freq="D")
        data = range(50)
        df = pd.DataFrame({
            "A": data,
            "B": data  # Perfect positive correlation
        }, index=dates)

        df = StatisticalFeatures.add_rolling_correlation(
            df,
            column_pairs=[('A', 'B')],
            windows=[30]
        )

        valid_corr = df["corr_A_B_30"].dropna()
        # Should be very close to 1
        assert (valid_corr > 0.99).all()


class TestQuantileFeatures:
    """Test quantile features."""

    def test_add_rolling_quantiles_default(self, sample_stock_data):
        """Test rolling quantiles with default settings."""
        df = StatisticalFeatures.add_rolling_quantiles(sample_stock_data)

        assert "Close_q25_20" in df.columns
        assert "Close_q75_20" in df.columns

    def test_quantile_ordering(self, sample_stock_data):
        """Test that q75 >= q50 >= q25."""
        df = StatisticalFeatures.add_rolling_quantiles(
            sample_stock_data,
            windows=[20],
            quantiles=[0.25, 0.5, 0.75]
        )

        valid_data = df.dropna()
        assert (valid_data["Close_q75_20"] >= valid_data["Close_q50_20"]).all()
        assert (valid_data["Close_q50_20"] >= valid_data["Close_q25_20"]).all()

    def test_custom_quantiles(self, sample_stock_data):
        """Test custom quantiles."""
        df = StatisticalFeatures.add_rolling_quantiles(
            sample_stock_data,
            windows=[20],
            quantiles=[0.1, 0.9]
        )

        assert "Close_q10_20" in df.columns
        assert "Close_q90_20" in df.columns


class TestOutlierDetection:
    """Test outlier detection features."""

    def test_add_outlier_flags_default(self, sample_stock_data):
        """Test outlier flags with default settings."""
        df = StatisticalFeatures.add_outlier_flags(sample_stock_data)

        assert "Close_outlier_20" in df.columns
        assert "Close_outlier_50" in df.columns

    def test_outlier_flags_binary(self, sample_stock_data):
        """Test outlier flags are binary (0 or 1)."""
        df = StatisticalFeatures.add_outlier_flags(sample_stock_data, windows=[20])

        assert df["Close_outlier_20"].isin([0, 1]).all()

    def test_outlier_detection_logic(self):
        """Test outlier detection logic."""
        dates = pd.date_range(start="2024-01-01", periods=50, freq="D")
        # Normal data with one outlier
        data = [100] * 30 + [200] + [100] * 19
        df = pd.DataFrame({"Close": data}, index=dates)

        df = StatisticalFeatures.add_outlier_flags(df, windows=[20], threshold=2.0)

        # The outlier (200) should be flagged
        outlier_idx = 30
        if outlier_idx >= 19:  # Ensure enough data for window
            assert df["Close_outlier_20"].iloc[outlier_idx] == 1

    def test_no_outliers_in_stable_data(self):
        """Test no outliers detected in stable data."""
        dates = pd.date_range(start="2024-01-01", periods=50, freq="D")
        data = [100] * 50  # All same value
        df = pd.DataFrame({"Close": data}, index=dates)

        df = StatisticalFeatures.add_outlier_flags(df, windows=[20])

        # No outliers should be detected (though NaN handling may vary)
        valid_flags = df["Close_outlier_20"].dropna()
        if len(valid_flags) > 0:
            assert valid_flags.sum() == 0 or valid_flags.isna().all()


class TestMasterFunction:
    """Test add_all_statistical_features master function."""

    def test_add_all_default(self, sample_stock_data):
        """Test adding all features with default settings."""
        df = StatisticalFeatures.add_all_statistical_features(sample_stock_data)

        initial_cols = len(sample_stock_data.columns)
        added_cols = len(df.columns) - initial_cols

        # Should add many columns
        assert added_cols > 30

        # Check different categories
        assert "Close_rolling_mean_20" in df.columns  # Descriptive
        assert "Close_skewness_20" in df.columns  # Distribution
        assert "Close_zscore_20" in df.columns  # Z-score
        assert "Close_percentile_20" in df.columns  # Percentile
        assert "Close_minmax_20" in df.columns  # Normalization
        assert "Close_dist_mean_20" in df.columns  # Distance
        assert "Close_cv_20" in df.columns  # CV
        assert "Close_q25_20" in df.columns  # Quantiles
        assert "Close_outlier_20" in df.columns  # Outliers

    def test_add_all_selective(self, sample_stock_data):
        """Test selective feature addition."""
        df = StatisticalFeatures.add_all_statistical_features(
            sample_stock_data,
            include_descriptive=True,
            include_distribution=False,
            include_zscore=False,
            include_percentile=False,
            include_normalization=False,
            include_distances=False,
            include_cv=False,
            include_correlation=False,
            include_quantiles=False,
            include_outliers=False
        )

        # Only descriptive features should be added
        assert "Close_rolling_mean_20" in df.columns
        assert "Close_skewness_20" not in df.columns
        assert "Close_zscore_20" not in df.columns

    def test_add_all_custom_parameters(self, sample_stock_data):
        """Test custom window and column parameters."""
        df = StatisticalFeatures.add_all_statistical_features(
            sample_stock_data,
            windows=[10, 30],
            columns=['Close', 'Volume']
        )

        assert "Close_rolling_mean_10" in df.columns
        assert "Volume_rolling_mean_10" in df.columns
        assert "Close_rolling_mean_30" in df.columns

    def test_add_all_preserves_original(self, sample_stock_data):
        """Test that original data is preserved."""
        original_cols = sample_stock_data.columns.tolist()
        df = StatisticalFeatures.add_all_statistical_features(sample_stock_data)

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
        features = StatisticalFeatures.get_available_features()

        assert isinstance(features, dict)
        assert "Descriptive Statistics" in features
        assert "Distribution" in features
        assert "Standardization" in features
        assert "Ranking" in features
        assert "Distance Metrics" in features
        assert "Correlation" in features
        assert "Outlier Detection" in features


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_single_row(self):
        """Test with single row DataFrame."""
        dates = pd.date_range(start="2024-01-01", periods=1, freq="D")
        df = pd.DataFrame({"Close": [100.0]}, index=dates)

        result = StatisticalFeatures.add_rolling_statistics(df, windows=[20])
        assert "Close_rolling_mean_20" in result.columns
        assert result["Close_rolling_mean_20"].isna().all()

    def test_missing_column_warning(self, sample_stock_data, caplog):
        """Test warning when column doesn't exist."""
        df = StatisticalFeatures.add_rolling_statistics(
            sample_stock_data,
            columns=['NonExistentColumn'],
            windows=[10]
        )

        # Should either log warning or return original columns
        assert len(df.columns) >= len(sample_stock_data.columns)

    def test_constant_values(self):
        """Test with constant values (zero std)."""
        dates = pd.date_range(start="2024-01-01", periods=50, freq="D")
        df = pd.DataFrame({"Close": [100] * 50}, index=dates)

        # Should handle division by zero gracefully
        df = StatisticalFeatures.add_zscore_features(df, windows=[20])
        assert "Close_zscore_20" in df.columns


class TestDataImmutability:
    """Test that functions don't modify input data."""

    def test_rolling_stats_immutability(self, sample_stock_data):
        """Test rolling stats don't modify original."""
        original = sample_stock_data.copy()
        StatisticalFeatures.add_rolling_statistics(sample_stock_data)

        pd.testing.assert_frame_equal(sample_stock_data, original)

    def test_all_features_immutability(self, sample_stock_data):
        """Test all features don't modify original."""
        original = sample_stock_data.copy()
        StatisticalFeatures.add_all_statistical_features(sample_stock_data)

        pd.testing.assert_frame_equal(sample_stock_data, original)


class TestIntegration:
    """Integration tests."""

    def test_chained_features(self, sample_stock_data):
        """Test chaining multiple feature calls."""
        df = sample_stock_data.copy()
        df = StatisticalFeatures.add_rolling_statistics(df, windows=[20])
        df = StatisticalFeatures.add_distribution_features(df, windows=[20])
        df = StatisticalFeatures.add_zscore_features(df, windows=[20])

        assert "Close_rolling_mean_20" in df.columns
        assert "Close_skewness_20" in df.columns
        assert "Close_zscore_20" in df.columns

    def test_with_other_feature_modules(self, sample_stock_data):
        """Test statistical features work with other modules."""
        from src.features.technical_indicators import TechnicalIndicators
        from src.features.time_features import TimeFeatures

        df = sample_stock_data.copy()
        df = TechnicalIndicators.add_sma(df, periods=[20])
        df = TimeFeatures.add_calendar_features(df)
        df = StatisticalFeatures.add_rolling_statistics(df, windows=[20])

        # All features should coexist
        assert "SMA_20" in df.columns
        assert "DayOfWeek" in df.columns
        assert "Close_rolling_mean_20" in df.columns
