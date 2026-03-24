"""Technical analysis indicators for stock market data.

This module provides comprehensive technical indicators using the ta library
and custom implementations. All indicators are calculated on OHLCV data.
"""
from typing import List, Optional
import pandas as pd
import numpy as np
from loguru import logger

try:
    import ta
    TA_AVAILABLE = True
except ImportError:
    TA_AVAILABLE = False
    logger.warning("ta library not installed. Some indicators may not be available.")


class TechnicalIndicators:
    """Calculate technical analysis indicators for stock data.

    Supports 15+ indicators including:
    - Moving Averages (SMA, EMA)
    - Momentum Indicators (RSI, Stochastic)
    - Trend Indicators (MACD, Bollinger Bands)
    - Volatility Indicators (ATR, Bollinger Bands)
    - Volume Indicators (OBV)
    """

    # Moving Averages
    @staticmethod
    def add_sma(
        df: pd.DataFrame,
        column: str = "Close",
        periods: List[int] = [20, 50, 200]
    ) -> pd.DataFrame:
        """Add Simple Moving Average (SMA).

        Args:
            df: Input DataFrame with OHLCV data
            column: Column to calculate SMA on (default: Close)
            periods: List of periods for SMA (default: [20, 50, 200])

        Returns:
            DataFrame with SMA columns added

        Example:
            df = TechnicalIndicators.add_sma(df, periods=[20, 50])
            # Adds: SMA_20, SMA_50
        """
        df = df.copy()

        for period in periods:
            col_name = f"SMA_{period}"
            df[col_name] = df[column].rolling(window=period).mean()
            logger.debug(f"Added {col_name}")

        return df

    @staticmethod
    def add_ema(
        df: pd.DataFrame,
        column: str = "Close",
        periods: List[int] = [12, 26, 50]
    ) -> pd.DataFrame:
        """Add Exponential Moving Average (EMA).

        Args:
            df: Input DataFrame with OHLCV data
            column: Column to calculate EMA on (default: Close)
            periods: List of periods for EMA (default: [12, 26, 50])

        Returns:
            DataFrame with EMA columns added

        Example:
            df = TechnicalIndicators.add_ema(df, periods=[12, 26])
            # Adds: EMA_12, EMA_26
        """
        df = df.copy()

        for period in periods:
            col_name = f"EMA_{period}"
            df[col_name] = df[column].ewm(span=period, adjust=False).mean()
            logger.debug(f"Added {col_name}")

        return df

    # Momentum Indicators
    @staticmethod
    def add_rsi(
        df: pd.DataFrame,
        column: str = "Close",
        period: int = 14
    ) -> pd.DataFrame:
        """Add Relative Strength Index (RSI).

        RSI measures the magnitude of recent price changes to evaluate
        overbought or oversold conditions (0-100 scale).

        Args:
            df: Input DataFrame with OHLCV data
            column: Column to calculate RSI on (default: Close)
            period: Period for RSI calculation (default: 14)

        Returns:
            DataFrame with RSI column added

        Interpretation:
            RSI > 70: Overbought (potential sell signal)
            RSI < 30: Oversold (potential buy signal)
        """
        df = df.copy()

        if TA_AVAILABLE:
            df['RSI'] = ta.momentum.RSIIndicator(
                close=df[column],
                window=period
            ).rsi()
        else:
            # Manual RSI calculation
            delta = df[column].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            df['RSI'] = 100 - (100 / (1 + rs))

        logger.debug(f"Added RSI_{period}")
        return df

    @staticmethod
    def add_macd(
        df: pd.DataFrame,
        column: str = "Close",
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ) -> pd.DataFrame:
        """Add MACD (Moving Average Convergence Divergence).

        MACD shows the relationship between two moving averages.

        Args:
            df: Input DataFrame with OHLCV data
            column: Column to calculate MACD on (default: Close)
            fast_period: Fast EMA period (default: 12)
            slow_period: Slow EMA period (default: 26)
            signal_period: Signal line period (default: 9)

        Returns:
            DataFrame with MACD, MACD_Signal, and MACD_Histogram columns

        Interpretation:
            MACD > Signal: Bullish (buy signal)
            MACD < Signal: Bearish (sell signal)
            Histogram: Difference between MACD and Signal
        """
        df = df.copy()

        if TA_AVAILABLE:
            macd_indicator = ta.trend.MACD(
                close=df[column],
                window_fast=fast_period,
                window_slow=slow_period,
                window_sign=signal_period
            )
            df['MACD'] = macd_indicator.macd()
            df['MACD_Signal'] = macd_indicator.macd_signal()
            df['MACD_Histogram'] = macd_indicator.macd_diff()
        else:
            # Manual MACD calculation
            ema_fast = df[column].ewm(span=fast_period, adjust=False).mean()
            ema_slow = df[column].ewm(span=slow_period, adjust=False).mean()
            df['MACD'] = ema_fast - ema_slow
            df['MACD_Signal'] = df['MACD'].ewm(span=signal_period, adjust=False).mean()
            df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']

        logger.debug(f"Added MACD ({fast_period}, {slow_period}, {signal_period})")
        return df

    @staticmethod
    def add_stochastic(
        df: pd.DataFrame,
        period: int = 14,
        smooth_k: int = 3,
        smooth_d: int = 3
    ) -> pd.DataFrame:
        """Add Stochastic Oscillator.

        Compares closing price to price range over a period.

        Args:
            df: Input DataFrame with OHLCV data
            period: Look-back period (default: 14)
            smooth_k: %K smoothing period (default: 3)
            smooth_d: %D smoothing period (default: 3)

        Returns:
            DataFrame with Stochastic_K and Stochastic_D columns

        Interpretation:
            %K > 80: Overbought
            %K < 20: Oversold
        """
        df = df.copy()

        if TA_AVAILABLE:
            stoch = ta.momentum.StochasticOscillator(
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                window=period,
                smooth_window=smooth_k
            )
            df['Stochastic_K'] = stoch.stoch()
            df['Stochastic_D'] = stoch.stoch_signal()
        else:
            # Manual Stochastic calculation
            low_min = df['Low'].rolling(window=period).min()
            high_max = df['High'].rolling(window=period).max()
            df['Stochastic_K'] = 100 * ((df['Close'] - low_min) / (high_max - low_min))
            df['Stochastic_K'] = df['Stochastic_K'].rolling(window=smooth_k).mean()
            df['Stochastic_D'] = df['Stochastic_K'].rolling(window=smooth_d).mean()

        logger.debug(f"Added Stochastic ({period}, {smooth_k}, {smooth_d})")
        return df

    # Volatility Indicators
    @staticmethod
    def add_bollinger_bands(
        df: pd.DataFrame,
        column: str = "Close",
        period: int = 20,
        std_dev: float = 2.0
    ) -> pd.DataFrame:
        """Add Bollinger Bands.

        Bollinger Bands consist of a middle band (SMA) and two outer bands
        (standard deviations away from the middle).

        Args:
            df: Input DataFrame with OHLCV data
            column: Column to calculate bands on (default: Close)
            period: Period for moving average (default: 20)
            std_dev: Number of standard deviations (default: 2.0)

        Returns:
            DataFrame with BB_Middle, BB_Upper, BB_Lower, BB_Width columns

        Interpretation:
            Price near upper band: Overbought
            Price near lower band: Oversold
            BB_Width: Volatility measure
        """
        df = df.copy()

        if TA_AVAILABLE:
            bb = ta.volatility.BollingerBands(
                close=df[column],
                window=period,
                window_dev=std_dev
            )
            df['BB_Middle'] = bb.bollinger_mavg()
            df['BB_Upper'] = bb.bollinger_hband()
            df['BB_Lower'] = bb.bollinger_lband()
            df['BB_Width'] = bb.bollinger_wband()
        else:
            # Manual Bollinger Bands calculation
            df['BB_Middle'] = df[column].rolling(window=period).mean()
            rolling_std = df[column].rolling(window=period).std()
            df['BB_Upper'] = df['BB_Middle'] + (rolling_std * std_dev)
            df['BB_Lower'] = df['BB_Middle'] - (rolling_std * std_dev)
            df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / df['BB_Middle']

        logger.debug(f"Added Bollinger Bands ({period}, {std_dev})")
        return df

    @staticmethod
    def add_atr(
        df: pd.DataFrame,
        period: int = 14
    ) -> pd.DataFrame:
        """Add Average True Range (ATR).

        ATR measures market volatility.

        Args:
            df: Input DataFrame with OHLCV data
            period: Period for ATR calculation (default: 14)

        Returns:
            DataFrame with ATR column added

        Interpretation:
            High ATR: High volatility
            Low ATR: Low volatility
        """
        df = df.copy()

        if TA_AVAILABLE:
            df['ATR'] = ta.volatility.AverageTrueRange(
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                window=period
            ).average_true_range()
        else:
            # Manual ATR calculation
            high_low = df['High'] - df['Low']
            high_close = np.abs(df['High'] - df['Close'].shift())
            low_close = np.abs(df['Low'] - df['Close'].shift())
            true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
            df['ATR'] = true_range.rolling(window=period).mean()

        logger.debug(f"Added ATR_{period}")
        return df

    # Volume Indicators
    @staticmethod
    def add_obv(df: pd.DataFrame) -> pd.DataFrame:
        """Add On-Balance Volume (OBV).

        OBV uses volume flow to predict changes in stock price.

        Args:
            df: Input DataFrame with OHLCV data

        Returns:
            DataFrame with OBV column added

        Interpretation:
            Rising OBV: Buying pressure
            Falling OBV: Selling pressure
        """
        df = df.copy()

        if TA_AVAILABLE:
            df['OBV'] = ta.volume.OnBalanceVolumeIndicator(
                close=df['Close'],
                volume=df['Volume']
            ).on_balance_volume()
        else:
            # Manual OBV calculation
            obv = [0]
            for i in range(1, len(df)):
                if df['Close'].iloc[i] > df['Close'].iloc[i-1]:
                    obv.append(obv[-1] + df['Volume'].iloc[i])
                elif df['Close'].iloc[i] < df['Close'].iloc[i-1]:
                    obv.append(obv[-1] - df['Volume'].iloc[i])
                else:
                    obv.append(obv[-1])
            df['OBV'] = obv

        logger.debug("Added OBV")
        return df

    # Additional Indicators
    @staticmethod
    def add_roc(
        df: pd.DataFrame,
        column: str = "Close",
        period: int = 12
    ) -> pd.DataFrame:
        """Add Rate of Change (ROC).

        ROC measures the percentage change between current and past prices.

        Args:
            df: Input DataFrame
            column: Column to calculate ROC on
            period: Look-back period (default: 12)

        Returns:
            DataFrame with ROC column
        """
        df = df.copy()
        df['ROC'] = ((df[column] - df[column].shift(period)) / df[column].shift(period)) * 100
        logger.debug(f"Added ROC_{period}")
        return df

    @staticmethod
    def add_cci(
        df: pd.DataFrame,
        period: int = 20
    ) -> pd.DataFrame:
        """Add Commodity Channel Index (CCI).

        CCI measures the current price level relative to an average price level.

        Args:
            df: Input DataFrame
            period: Period for CCI calculation (default: 20)

        Returns:
            DataFrame with CCI column
        """
        df = df.copy()

        if TA_AVAILABLE:
            df['CCI'] = ta.trend.CCIIndicator(
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                window=period
            ).cci()
        else:
            # Manual CCI calculation
            tp = (df['High'] + df['Low'] + df['Close']) / 3
            sma_tp = tp.rolling(window=period).mean()
            mad = tp.rolling(window=period).apply(lambda x: np.abs(x - x.mean()).mean())
            df['CCI'] = (tp - sma_tp) / (0.015 * mad)

        logger.debug(f"Added CCI_{period}")
        return df

    @staticmethod
    def add_williams_r(
        df: pd.DataFrame,
        period: int = 14
    ) -> pd.DataFrame:
        """Add Williams %R.

        Williams %R is a momentum indicator (similar to Stochastic).

        Args:
            df: Input DataFrame
            period: Look-back period (default: 14)

        Returns:
            DataFrame with Williams_R column
        """
        df = df.copy()

        if TA_AVAILABLE:
            df['Williams_R'] = ta.momentum.WilliamsRIndicator(
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                lbp=period
            ).williams_r()
        else:
            # Manual Williams %R calculation
            highest_high = df['High'].rolling(window=period).max()
            lowest_low = df['Low'].rolling(window=period).min()
            df['Williams_R'] = -100 * ((highest_high - df['Close']) / (highest_high - lowest_low))

        logger.debug(f"Added Williams_R_{period}")
        return df

    # Master Function
    @staticmethod
    def add_all_technical_indicators(
        df: pd.DataFrame,
        include_ma: bool = True,
        include_momentum: bool = True,
        include_volatility: bool = True,
        include_volume: bool = True,
        include_additional: bool = True
    ) -> pd.DataFrame:
        """Add all technical indicators at once.

        This is a convenience function that adds all indicators with default parameters.

        Args:
            df: Input DataFrame with OHLCV data
            include_ma: Include Moving Averages (SMA, EMA)
            include_momentum: Include Momentum indicators (RSI, MACD, Stochastic)
            include_volatility: Include Volatility indicators (BB, ATR)
            include_volume: Include Volume indicators (OBV)
            include_additional: Include Additional indicators (ROC, CCI, Williams %R)

        Returns:
            DataFrame with all selected indicators added

        Example:
            # Add all indicators
            df = TechnicalIndicators.add_all_technical_indicators(df)

            # Add only momentum and volatility
            df = TechnicalIndicators.add_all_technical_indicators(
                df,
                include_ma=False,
                include_volume=False,
                include_additional=False
            )
        """
        df = df.copy()

        logger.info("Adding all technical indicators...")
        initial_cols = len(df.columns)

        # Moving Averages
        if include_ma:
            df = TechnicalIndicators.add_sma(df, periods=[20, 50, 200])
            df = TechnicalIndicators.add_ema(df, periods=[12, 26, 50])

        # Momentum Indicators
        if include_momentum:
            df = TechnicalIndicators.add_rsi(df)
            df = TechnicalIndicators.add_macd(df)
            df = TechnicalIndicators.add_stochastic(df)

        # Volatility Indicators
        if include_volatility:
            df = TechnicalIndicators.add_bollinger_bands(df)
            df = TechnicalIndicators.add_atr(df)

        # Volume Indicators
        if include_volume:
            df = TechnicalIndicators.add_obv(df)

        # Additional Indicators
        if include_additional:
            df = TechnicalIndicators.add_roc(df)
            df = TechnicalIndicators.add_cci(df)
            df = TechnicalIndicators.add_williams_r(df)

        added_cols = len(df.columns) - initial_cols
        logger.info(f"Added {added_cols} technical indicator columns")

        return df

    @staticmethod
    def get_available_indicators() -> dict:
        """Get list of available indicators.

        Returns:
            Dictionary categorizing all available indicators
        """
        return {
            "Moving Averages": ["SMA", "EMA"],
            "Momentum": ["RSI", "MACD", "Stochastic", "ROC", "Williams %R"],
            "Volatility": ["Bollinger Bands", "ATR"],
            "Volume": ["OBV"],
            "Trend": ["CCI", "MACD"],
        }
