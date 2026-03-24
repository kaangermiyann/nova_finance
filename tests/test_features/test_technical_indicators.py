"""Unit tests for TechnicalIndicators class.

Tests all technical indicators including:
- Moving Averages (SMA, EMA)
- Momentum Indicators (RSI, MACD, Stochastic)
- Volatility Indicators (Bollinger Bands, ATR)
- Volume Indicators (OBV)
- Additional Indicators (ROC, CCI, Williams %R)
"""
import pytest
import pandas as pd
import numpy as np
from unittest.mock import patch
from src.features.technical_indicators import TechnicalIndicators


class TestMovingAverages:
    """Test Moving Average indicators."""

    def test_add_sma_default_periods(self, sample_stock_data):
        """Test SMA with default periods."""
        df = TechnicalIndicators.add_sma(sample_stock_data)

        assert "SMA_20" in df.columns
        assert "SMA_50" in df.columns
        assert "SMA_200" in df.columns
        assert len(df) == len(sample_stock_data)

        # Check SMA_20 calculation (first 19 should be NaN)
        assert df["SMA_20"].iloc[:19].isna().all()
        assert not df["SMA_20"].iloc[19:].isna().any()

    def test_add_sma_custom_periods(self, sample_stock_data):
        """Test SMA with custom periods."""
        df = TechnicalIndicators.add_sma(sample_stock_data, periods=[10, 30])

        assert "SMA_10" in df.columns
        assert "SMA_30" in df.columns
        assert "SMA_20" not in df.columns

    def test_add_sma_custom_column(self, sample_stock_data):
        """Test SMA on custom column."""
        df = TechnicalIndicators.add_sma(sample_stock_data, column="High", periods=[20])

        assert "SMA_20" in df.columns
        # Verify it's calculated on High, not Close
        expected = sample_stock_data["High"].rolling(window=20).mean()
        pd.testing.assert_series_equal(df["SMA_20"], expected, check_names=False)

    def test_add_ema_default_periods(self, sample_stock_data):
        """Test EMA with default periods."""
        df = TechnicalIndicators.add_ema(sample_stock_data)

        assert "EMA_12" in df.columns
        assert "EMA_26" in df.columns
        assert "EMA_50" in df.columns

    def test_add_ema_custom_periods(self, sample_stock_data):
        """Test EMA with custom periods."""
        df = TechnicalIndicators.add_ema(sample_stock_data, periods=[9, 21])

        assert "EMA_9" in df.columns
        assert "EMA_21" in df.columns

    def test_sma_ema_values_differ(self, sample_stock_data):
        """Test that SMA and EMA produce different values."""
        df = TechnicalIndicators.add_sma(sample_stock_data, periods=[20])
        df = TechnicalIndicators.add_ema(df, periods=[20])

        # They should be different (EMA gives more weight to recent values)
        assert not df["SMA_20"].equals(df["EMA_20"])


class TestMomentumIndicators:
    """Test Momentum indicators."""

    def test_add_rsi_default(self, sample_stock_data):
        """Test RSI with default parameters."""
        df = TechnicalIndicators.add_rsi(sample_stock_data)

        assert "RSI" in df.columns
        assert len(df) == len(sample_stock_data)

        # RSI should be between 0 and 100
        valid_rsi = df["RSI"].dropna()
        assert (valid_rsi >= 0).all()
        assert (valid_rsi <= 100).all()

    def test_add_rsi_custom_period(self, sample_stock_data):
        """Test RSI with custom period."""
        df = TechnicalIndicators.add_rsi(sample_stock_data, period=7)

        assert "RSI" in df.columns
        # First values should be NaN (ta library produces values after period-1)
        assert df["RSI"].iloc[:6].isna().all()
        # RSI values should be valid where not NaN
        valid_rsi = df["RSI"].dropna()
        assert (valid_rsi >= 0).all()
        assert (valid_rsi <= 100).all()

    @patch("src.features.technical_indicators.TA_AVAILABLE", False)
    def test_add_rsi_manual_calculation(self, sample_stock_data):
        """Test RSI manual calculation when ta library not available."""
        df = TechnicalIndicators.add_rsi(sample_stock_data, period=14)

        assert "RSI" in df.columns
        valid_rsi = df["RSI"].dropna()
        assert (valid_rsi >= 0).all()
        assert (valid_rsi <= 100).all()

    def test_add_macd_default(self, sample_stock_data):
        """Test MACD with default parameters."""
        df = TechnicalIndicators.add_macd(sample_stock_data)

        assert "MACD" in df.columns
        assert "MACD_Signal" in df.columns
        assert "MACD_Histogram" in df.columns

        # Histogram should equal MACD - Signal
        histogram_check = df["MACD"] - df["MACD_Signal"]
        pd.testing.assert_series_equal(
            df["MACD_Histogram"],
            histogram_check,
            check_names=False
        )

    def test_add_macd_custom_periods(self, sample_stock_data):
        """Test MACD with custom periods."""
        df = TechnicalIndicators.add_macd(
            sample_stock_data,
            fast_period=8,
            slow_period=17,
            signal_period=9
        )

        assert "MACD" in df.columns
        assert "MACD_Signal" in df.columns

    @patch("src.features.technical_indicators.TA_AVAILABLE", False)
    def test_add_macd_manual_calculation(self, sample_stock_data):
        """Test MACD manual calculation."""
        df = TechnicalIndicators.add_macd(sample_stock_data)

        assert "MACD" in df.columns
        assert "MACD_Signal" in df.columns
        assert "MACD_Histogram" in df.columns

    def test_add_stochastic_default(self, sample_stock_data):
        """Test Stochastic oscillator with default parameters."""
        df = TechnicalIndicators.add_stochastic(sample_stock_data)

        assert "Stochastic_K" in df.columns
        assert "Stochastic_D" in df.columns

        # Stochastic should be between 0 and 100
        valid_k = df["Stochastic_K"].dropna()
        assert (valid_k >= 0).all()
        assert (valid_k <= 100).all()

    def test_add_stochastic_custom_periods(self, sample_stock_data):
        """Test Stochastic with custom periods."""
        df = TechnicalIndicators.add_stochastic(
            sample_stock_data,
            period=21,
            smooth_k=5,
            smooth_d=5
        )

        assert "Stochastic_K" in df.columns
        assert "Stochastic_D" in df.columns

    @patch("src.features.technical_indicators.TA_AVAILABLE", False)
    def test_add_stochastic_manual_calculation(self, sample_stock_data):
        """Test Stochastic manual calculation."""
        df = TechnicalIndicators.add_stochastic(sample_stock_data)

        valid_k = df["Stochastic_K"].dropna()
        assert (valid_k >= 0).all()
        assert (valid_k <= 100).all()


class TestVolatilityIndicators:
    """Test Volatility indicators."""

    def test_add_bollinger_bands_default(self, sample_stock_data):
        """Test Bollinger Bands with default parameters."""
        df = TechnicalIndicators.add_bollinger_bands(sample_stock_data)

        assert "BB_Middle" in df.columns
        assert "BB_Upper" in df.columns
        assert "BB_Lower" in df.columns
        assert "BB_Width" in df.columns

        # Upper should be > Middle > Lower
        valid_data = df.dropna()
        assert (valid_data["BB_Upper"] >= valid_data["BB_Middle"]).all()
        assert (valid_data["BB_Middle"] >= valid_data["BB_Lower"]).all()

    def test_add_bollinger_bands_custom_params(self, sample_stock_data):
        """Test Bollinger Bands with custom parameters."""
        df = TechnicalIndicators.add_bollinger_bands(
            sample_stock_data,
            period=10,
            std_dev=1.5
        )

        assert "BB_Middle" in df.columns
        assert "BB_Upper" in df.columns
        assert "BB_Lower" in df.columns

    @patch("src.features.technical_indicators.TA_AVAILABLE", False)
    def test_add_bollinger_bands_manual_calculation(self, sample_stock_data):
        """Test Bollinger Bands manual calculation."""
        df = TechnicalIndicators.add_bollinger_bands(sample_stock_data, period=20)

        # Middle band should equal SMA_20
        expected_middle = sample_stock_data["Close"].rolling(window=20).mean()
        pd.testing.assert_series_equal(
            df["BB_Middle"],
            expected_middle,
            check_names=False
        )

    def test_add_atr_default(self, sample_stock_data):
        """Test ATR with default parameters."""
        df = TechnicalIndicators.add_atr(sample_stock_data)

        assert "ATR" in df.columns
        # ATR should be positive
        valid_atr = df["ATR"].dropna()
        assert (valid_atr >= 0).all()

    def test_add_atr_custom_period(self, sample_stock_data):
        """Test ATR with custom period."""
        df = TechnicalIndicators.add_atr(sample_stock_data, period=7)

        assert "ATR" in df.columns

    @patch("src.features.technical_indicators.TA_AVAILABLE", False)
    def test_add_atr_manual_calculation(self, sample_stock_data):
        """Test ATR manual calculation."""
        df = TechnicalIndicators.add_atr(sample_stock_data)

        assert "ATR" in df.columns
        valid_atr = df["ATR"].dropna()
        assert (valid_atr >= 0).all()


class TestVolumeIndicators:
    """Test Volume indicators."""

    def test_add_obv_default(self, sample_stock_data):
        """Test OBV calculation."""
        df = TechnicalIndicators.add_obv(sample_stock_data)

        assert "OBV" in df.columns
        assert len(df) == len(sample_stock_data)

        # OBV should not have NaN values
        assert not df["OBV"].isna().any()

    @patch("src.features.technical_indicators.TA_AVAILABLE", False)
    def test_add_obv_manual_calculation(self, sample_stock_data):
        """Test OBV manual calculation."""
        df = TechnicalIndicators.add_obv(sample_stock_data)

        assert "OBV" in df.columns
        assert df["OBV"].iloc[0] == 0

    @patch("src.features.technical_indicators.TA_AVAILABLE", False)
    def test_obv_logic(self):
        """Test OBV calculation logic with manual implementation."""
        # Create simple test data
        data = {
            "Close": [100, 105, 103, 108, 107],
            "Volume": [1000, 1500, 2000, 1800, 1200]
        }
        df = pd.DataFrame(data)

        df = TechnicalIndicators.add_obv(df)

        # OBV should be:
        # 0: 0
        # 1: 0 + 1500 = 1500 (price up)
        # 2: 1500 - 2000 = -500 (price down)
        # 3: -500 + 1800 = 1300 (price up)
        # 4: 1300 - 1200 = 100 (price down)
        expected = [0, 1500, -500, 1300, 100]
        assert df["OBV"].tolist() == expected


class TestAdditionalIndicators:
    """Test additional indicators."""

    def test_add_roc_default(self, sample_stock_data):
        """Test ROC with default parameters."""
        df = TechnicalIndicators.add_roc(sample_stock_data)

        assert "ROC" in df.columns
        # First 12 values should be NaN
        assert df["ROC"].iloc[:12].isna().all()

    def test_add_roc_custom_period(self, sample_stock_data):
        """Test ROC with custom period."""
        df = TechnicalIndicators.add_roc(sample_stock_data, period=5)

        assert "ROC" in df.columns
        assert df["ROC"].iloc[:5].isna().all()

    def test_add_cci_default(self, sample_stock_data):
        """Test CCI with default parameters."""
        df = TechnicalIndicators.add_cci(sample_stock_data)

        assert "CCI" in df.columns

    @patch("src.features.technical_indicators.TA_AVAILABLE", False)
    def test_add_cci_manual_calculation(self, sample_stock_data):
        """Test CCI manual calculation."""
        df = TechnicalIndicators.add_cci(sample_stock_data, period=20)

        assert "CCI" in df.columns

    def test_add_williams_r_default(self, sample_stock_data):
        """Test Williams %R with default parameters."""
        df = TechnicalIndicators.add_williams_r(sample_stock_data)

        assert "Williams_R" in df.columns

        # Williams %R should be between -100 and 0
        valid_wr = df["Williams_R"].dropna()
        assert (valid_wr >= -100).all()
        assert (valid_wr <= 0).all()

    @patch("src.features.technical_indicators.TA_AVAILABLE", False)
    def test_add_williams_r_manual_calculation(self, sample_stock_data):
        """Test Williams %R manual calculation."""
        df = TechnicalIndicators.add_williams_r(sample_stock_data)

        valid_wr = df["Williams_R"].dropna()
        assert (valid_wr >= -100).all()
        assert (valid_wr <= 0).all()


class TestMasterFunction:
    """Test add_all_technical_indicators master function."""

    def test_add_all_default(self, sample_stock_data):
        """Test adding all indicators with default settings."""
        df = TechnicalIndicators.add_all_technical_indicators(sample_stock_data)

        initial_cols = len(sample_stock_data.columns)
        added_cols = len(df.columns) - initial_cols

        # Should add many columns
        assert added_cols > 20

        # Check each category
        assert "SMA_20" in df.columns  # MA
        assert "RSI" in df.columns  # Momentum
        assert "BB_Middle" in df.columns  # Volatility
        assert "OBV" in df.columns  # Volume
        assert "ROC" in df.columns  # Additional

    def test_add_all_selective_categories(self, sample_stock_data):
        """Test adding only specific categories."""
        df = TechnicalIndicators.add_all_technical_indicators(
            sample_stock_data,
            include_ma=True,
            include_momentum=False,
            include_volatility=False,
            include_volume=False,
            include_additional=False
        )

        # Only MA indicators should be added
        assert "SMA_20" in df.columns
        assert "EMA_12" in df.columns
        assert "RSI" not in df.columns
        assert "BB_Middle" not in df.columns
        assert "OBV" not in df.columns

    def test_add_all_only_momentum(self, sample_stock_data):
        """Test adding only momentum indicators."""
        df = TechnicalIndicators.add_all_technical_indicators(
            sample_stock_data,
            include_ma=False,
            include_momentum=True,
            include_volatility=False,
            include_volume=False,
            include_additional=False
        )

        assert "RSI" in df.columns
        assert "MACD" in df.columns
        assert "Stochastic_K" in df.columns
        assert "SMA_20" not in df.columns

    def test_add_all_preserves_original_data(self, sample_stock_data):
        """Test that original data is preserved."""
        original_cols = sample_stock_data.columns.tolist()
        df = TechnicalIndicators.add_all_technical_indicators(sample_stock_data)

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

    def test_add_all_no_indicators(self, sample_stock_data):
        """Test with all categories disabled."""
        df = TechnicalIndicators.add_all_technical_indicators(
            sample_stock_data,
            include_ma=False,
            include_momentum=False,
            include_volatility=False,
            include_volume=False,
            include_additional=False
        )

        # Should return DataFrame with only original columns
        assert len(df.columns) == len(sample_stock_data.columns)


class TestUtilityFunctions:
    """Test utility functions."""

    def test_get_available_indicators(self):
        """Test get_available_indicators returns correct structure."""
        indicators = TechnicalIndicators.get_available_indicators()

        assert isinstance(indicators, dict)
        assert "Moving Averages" in indicators
        assert "Momentum" in indicators
        assert "Volatility" in indicators
        assert "Volume" in indicators
        assert "Trend" in indicators

        # Check some specific indicators
        assert "SMA" in indicators["Moving Averages"]
        assert "RSI" in indicators["Momentum"]
        assert "Bollinger Bands" in indicators["Volatility"]
        assert "OBV" in indicators["Volume"]


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_empty_dataframe(self):
        """Test with empty DataFrame."""
        df = pd.DataFrame()

        # Should handle gracefully (though may produce empty results)
        with pytest.raises(KeyError):
            TechnicalIndicators.add_sma(df)

    def test_single_row(self):
        """Test with single row DataFrame."""
        df = pd.DataFrame({
            "Close": [100.0],
            "High": [105.0],
            "Low": [95.0],
            "Volume": [1000]
        })

        result = TechnicalIndicators.add_sma(df, periods=[20])
        assert "SMA_20" in result.columns
        assert result["SMA_20"].isna().all()

    def test_missing_required_columns(self):
        """Test with missing required columns."""
        df = pd.DataFrame({
            "Close": [100, 101, 102]
        })

        # Should work for indicators that only need Close
        result = TechnicalIndicators.add_sma(df)
        assert "SMA_20" in result.columns

        # Should fail for indicators needing OHLC
        with pytest.raises(KeyError):
            TechnicalIndicators.add_atr(df)

    def test_all_nan_column(self):
        """Test with all NaN values."""
        df = pd.DataFrame({
            "Close": [np.nan] * 100,
            "High": [np.nan] * 100,
            "Low": [np.nan] * 100,
            "Volume": [np.nan] * 100
        })

        result = TechnicalIndicators.add_sma(df)
        assert result["SMA_20"].isna().all()

    def test_negative_prices(self):
        """Test with negative prices (invalid but shouldn't crash)."""
        df = pd.DataFrame({
            "Close": [-100, -101, -102] * 20,
            "High": [-95, -96, -97] * 20,
            "Low": [-105, -106, -107] * 20,
            "Volume": [1000, 1100, 1200] * 20
        })

        # Should not crash
        result = TechnicalIndicators.add_sma(df)
        assert "SMA_20" in result.columns

    def test_zero_volume(self):
        """Test with zero volume."""
        df = pd.DataFrame({
            "Close": [100, 101, 102] * 20,
            "Volume": [0, 0, 0] * 20
        })

        result = TechnicalIndicators.add_obv(df)
        assert "OBV" in result.columns

    def test_period_larger_than_data(self, sample_stock_data):
        """Test with period larger than available data."""
        df = sample_stock_data.head(10)  # Only 10 rows

        result = TechnicalIndicators.add_sma(df, periods=[200])
        assert "SMA_200" in result.columns
        assert result["SMA_200"].isna().all()


class TestDataImmutability:
    """Test that functions don't modify input data."""

    def test_sma_immutability(self, sample_stock_data):
        """Test SMA doesn't modify original DataFrame."""
        original = sample_stock_data.copy()
        TechnicalIndicators.add_sma(sample_stock_data)

        pd.testing.assert_frame_equal(sample_stock_data, original)

    def test_all_indicators_immutability(self, sample_stock_data):
        """Test all indicators don't modify original DataFrame."""
        original = sample_stock_data.copy()
        TechnicalIndicators.add_all_technical_indicators(sample_stock_data)

        pd.testing.assert_frame_equal(sample_stock_data, original)


class TestIntegration:
    """Integration tests combining multiple indicators."""

    def test_chained_indicators(self, sample_stock_data):
        """Test chaining multiple indicator calls."""
        df = sample_stock_data.copy()
        df = TechnicalIndicators.add_sma(df)
        df = TechnicalIndicators.add_ema(df)
        df = TechnicalIndicators.add_rsi(df)
        df = TechnicalIndicators.add_macd(df)

        # All indicators should be present
        assert "SMA_20" in df.columns
        assert "EMA_12" in df.columns
        assert "RSI" in df.columns
        assert "MACD" in df.columns

    def test_with_real_world_workflow(self, sample_stock_data):
        """Test realistic workflow with data loading and indicators."""
        # Simulate loading data, adding indicators, and analyzing
        df = sample_stock_data.copy()

        # Add indicators without SMA_200 (which requires more data than we have)
        df = TechnicalIndicators.add_sma(df, periods=[20, 50])
        df = TechnicalIndicators.add_ema(df, periods=[12, 26])
        df = TechnicalIndicators.add_rsi(df)
        df = TechnicalIndicators.add_macd(df)

        # Should be able to filter based on indicators
        valid_data = df.dropna()

        # Should have all required columns and some valid data
        assert len(valid_data) > 0
        assert "RSI" in valid_data.columns
        assert "MACD" in valid_data.columns
        assert "SMA_20" in valid_data.columns
