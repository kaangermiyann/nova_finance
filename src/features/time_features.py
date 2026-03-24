"""Time-based features for stock market data.

This module provides comprehensive time-based feature engineering capabilities
for stock market data analysis and ML models.
"""
from typing import List, Optional, Union
import pandas as pd
import numpy as np
from loguru import logger


class TimeFeatures:
    """Generate time-based features from stock data.

    Supports features including:
    - Calendar features (day, month, quarter, year)
    - Cyclical features (sin/cos encoding for periodicity)
    - Lagged features (previous values)
    - Rolling window statistics
    - Date markers (month/quarter start/end, holidays)
    """

    # Calendar Features
    @staticmethod
    def add_calendar_features(
        df: pd.DataFrame,
        include_day: bool = True,
        include_month: bool = True,
        include_quarter: bool = True,
        include_year: bool = True,
        include_week: bool = True
    ) -> pd.DataFrame:
        """Add calendar-based features.

        Args:
            df: Input DataFrame with DateTimeIndex
            include_day: Include day of week (0=Monday, 6=Sunday)
            include_month: Include month (1-12)
            include_quarter: Include quarter (1-4)
            include_year: Include year
            include_week: Include week of year (1-53)

        Returns:
            DataFrame with calendar features added

        Raises:
            ValueError: If DataFrame doesn't have DateTimeIndex

        Example:
            df = TimeFeatures.add_calendar_features(df)
            # Adds: DayOfWeek, Month, Quarter, Year, WeekOfYear
        """
        df = df.copy()

        if not isinstance(df.index, pd.DatetimeIndex):
            raise ValueError("DataFrame must have DateTimeIndex")

        if include_day:
            df['DayOfWeek'] = df.index.dayofweek  # 0=Monday, 6=Sunday
            df['DayName'] = df.index.day_name()
            logger.debug("Added DayOfWeek and DayName")

        if include_month:
            df['Month'] = df.index.month
            df['MonthName'] = df.index.month_name()
            logger.debug("Added Month and MonthName")

        if include_quarter:
            df['Quarter'] = df.index.quarter
            logger.debug("Added Quarter")

        if include_year:
            df['Year'] = df.index.year
            logger.debug("Added Year")

        if include_week:
            df['WeekOfYear'] = df.index.isocalendar().week
            logger.debug("Added WeekOfYear")

        return df

    @staticmethod
    def add_cyclical_features(
        df: pd.DataFrame,
        periods: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """Add cyclical features using sin/cos encoding.

        Cyclical encoding is important for ML models to understand that
        December (12) is close to January (1), or Sunday (6) is close to Monday (0).

        Args:
            df: Input DataFrame with DateTimeIndex
            periods: List of periods to encode. Options: ['day', 'month', 'quarter']
                    Default: ['day', 'month']

        Returns:
            DataFrame with cyclical features added

        Example:
            df = TimeFeatures.add_cyclical_features(df)
            # Adds: DayOfWeek_sin, DayOfWeek_cos, Month_sin, Month_cos
        """
        df = df.copy()

        if not isinstance(df.index, pd.DatetimeIndex):
            raise ValueError("DataFrame must have DateTimeIndex")

        if periods is None:
            periods = ['day', 'month']

        if 'day' in periods:
            day_of_week = df.index.dayofweek
            df['DayOfWeek_sin'] = np.sin(2 * np.pi * day_of_week / 7)
            df['DayOfWeek_cos'] = np.cos(2 * np.pi * day_of_week / 7)
            logger.debug("Added cyclical DayOfWeek features")

        if 'month' in periods:
            month = df.index.month
            df['Month_sin'] = np.sin(2 * np.pi * month / 12)
            df['Month_cos'] = np.cos(2 * np.pi * month / 12)
            logger.debug("Added cyclical Month features")

        if 'quarter' in periods:
            quarter = df.index.quarter
            df['Quarter_sin'] = np.sin(2 * np.pi * quarter / 4)
            df['Quarter_cos'] = np.cos(2 * np.pi * quarter / 4)
            logger.debug("Added cyclical Quarter features")

        return df

    @staticmethod
    def add_date_markers(
        df: pd.DataFrame,
        include_month_markers: bool = True,
        include_quarter_markers: bool = True,
        include_year_markers: bool = True
    ) -> pd.DataFrame:
        """Add binary markers for special dates.

        Args:
            df: Input DataFrame with DateTimeIndex
            include_month_markers: Include is_month_start, is_month_end
            include_quarter_markers: Include is_quarter_start, is_quarter_end
            include_year_markers: Include is_year_start, is_year_end

        Returns:
            DataFrame with date markers added

        Example:
            df = TimeFeatures.add_date_markers(df)
            # Adds: IsMonthStart, IsMonthEnd, IsQuarterStart, etc.
        """
        df = df.copy()

        if not isinstance(df.index, pd.DatetimeIndex):
            raise ValueError("DataFrame must have DateTimeIndex")

        if include_month_markers:
            df['IsMonthStart'] = df.index.is_month_start.astype(int)
            df['IsMonthEnd'] = df.index.is_month_end.astype(int)
            logger.debug("Added month markers")

        if include_quarter_markers:
            df['IsQuarterStart'] = df.index.is_quarter_start.astype(int)
            df['IsQuarterEnd'] = df.index.is_quarter_end.astype(int)
            logger.debug("Added quarter markers")

        if include_year_markers:
            df['IsYearStart'] = df.index.is_year_start.astype(int)
            df['IsYearEnd'] = df.index.is_year_end.astype(int)
            logger.debug("Added year markers")

        return df

    # Lagged Features
    @staticmethod
    def add_lagged_features(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        lags: List[int] = [1, 2, 3, 5, 10]
    ) -> pd.DataFrame:
        """Add lagged features (previous values).

        Args:
            df: Input DataFrame
            columns: Columns to create lags for (default: ['Close'])
            lags: List of lag periods (default: [1, 2, 3, 5, 10])

        Returns:
            DataFrame with lagged features added

        Example:
            df = TimeFeatures.add_lagged_features(df, columns=['Close'], lags=[1, 5])
            # Adds: Close_lag_1, Close_lag_5
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found in DataFrame, skipping")
                continue

            for lag in lags:
                lag_col_name = f"{col}_lag_{lag}"
                df[lag_col_name] = df[col].shift(lag)
                logger.debug(f"Added {lag_col_name}")

        return df

    @staticmethod
    def add_diff_features(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        periods: List[int] = [1, 5, 10]
    ) -> pd.DataFrame:
        """Add difference features (change from previous period).

        Args:
            df: Input DataFrame
            columns: Columns to create differences for (default: ['Close'])
            periods: List of difference periods (default: [1, 5, 10])

        Returns:
            DataFrame with difference features added

        Example:
            df = TimeFeatures.add_diff_features(df, columns=['Close'], periods=[1])
            # Adds: Close_diff_1 (today's close - yesterday's close)
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found in DataFrame, skipping")
                continue

            for period in periods:
                diff_col_name = f"{col}_diff_{period}"
                df[diff_col_name] = df[col].diff(period)
                logger.debug(f"Added {diff_col_name}")

        return df

    @staticmethod
    def add_pct_change_features(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        periods: List[int] = [1, 5, 10, 20]
    ) -> pd.DataFrame:
        """Add percentage change features.

        Args:
            df: Input DataFrame
            columns: Columns to create pct changes for (default: ['Close'])
            periods: List of periods (default: [1, 5, 10, 20])

        Returns:
            DataFrame with percentage change features added

        Example:
            df = TimeFeatures.add_pct_change_features(df, periods=[1, 5])
            # Adds: Close_pct_change_1, Close_pct_change_5
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found in DataFrame, skipping")
                continue

            for period in periods:
                pct_col_name = f"{col}_pct_change_{period}"
                df[pct_col_name] = df[col].pct_change(period) * 100  # Convert to percentage
                logger.debug(f"Added {pct_col_name}")

        return df

    # Rolling Window Features
    @staticmethod
    def add_rolling_mean(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [5, 10, 20]
    ) -> pd.DataFrame:
        """Add rolling mean features.

        Args:
            df: Input DataFrame
            columns: Columns to calculate rolling mean (default: ['Close', 'Volume'])
            windows: List of window sizes (default: [5, 10, 20])

        Returns:
            DataFrame with rolling mean features added

        Example:
            df = TimeFeatures.add_rolling_mean(df, windows=[5, 20])
            # Adds: Close_rolling_mean_5, Close_rolling_mean_20
        """
        df = df.copy()

        if columns is None:
            columns = ['Close', 'Volume']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found in DataFrame, skipping")
                continue

            for window in windows:
                roll_mean_col = f"{col}_rolling_mean_{window}"
                df[roll_mean_col] = df[col].rolling(window=window).mean()
                logger.debug(f"Added {roll_mean_col}")

        return df

    @staticmethod
    def add_rolling_std(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [5, 10, 20]
    ) -> pd.DataFrame:
        """Add rolling standard deviation features.

        Args:
            df: Input DataFrame
            columns: Columns to calculate rolling std (default: ['Close'])
            windows: List of window sizes (default: [5, 10, 20])

        Returns:
            DataFrame with rolling std features added

        Example:
            df = TimeFeatures.add_rolling_std(df, windows=[5, 20])
            # Adds: Close_rolling_std_5, Close_rolling_std_20
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found in DataFrame, skipping")
                continue

            for window in windows:
                roll_std_col = f"{col}_rolling_std_{window}"
                df[roll_std_col] = df[col].rolling(window=window).std()
                logger.debug(f"Added {roll_std_col}")

        return df

    @staticmethod
    def add_rolling_min_max(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [5, 10, 20]
    ) -> pd.DataFrame:
        """Add rolling min and max features.

        Args:
            df: Input DataFrame
            columns: Columns to calculate rolling min/max (default: ['Close'])
            windows: List of window sizes (default: [5, 10, 20])

        Returns:
            DataFrame with rolling min/max features added

        Example:
            df = TimeFeatures.add_rolling_min_max(df, windows=[5, 20])
            # Adds: Close_rolling_min_5, Close_rolling_max_5, etc.
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found in DataFrame, skipping")
                continue

            for window in windows:
                roll_min_col = f"{col}_rolling_min_{window}"
                roll_max_col = f"{col}_rolling_max_{window}"
                df[roll_min_col] = df[col].rolling(window=window).min()
                df[roll_max_col] = df[col].rolling(window=window).max()
                logger.debug(f"Added {roll_min_col} and {roll_max_col}")

        return df

    # Market-specific Features
    @staticmethod
    def add_returns_features(
        df: pd.DataFrame,
        periods: List[int] = [1, 5, 10, 20]
    ) -> pd.DataFrame:
        """Add return features (log returns).

        Args:
            df: Input DataFrame with 'Close' column
            periods: List of periods for returns (default: [1, 5, 10, 20])

        Returns:
            DataFrame with return features added

        Example:
            df = TimeFeatures.add_returns_features(df, periods=[1, 5])
            # Adds: Returns_1, Returns_5 (log returns)
        """
        df = df.copy()

        if 'Close' not in df.columns:
            raise ValueError("DataFrame must have 'Close' column")

        for period in periods:
            returns_col = f"Returns_{period}"
            df[returns_col] = np.log(df['Close'] / df['Close'].shift(period))
            logger.debug(f"Added {returns_col}")

        return df

    @staticmethod
    def add_volatility_features(
        df: pd.DataFrame,
        windows: List[int] = [5, 10, 20]
    ) -> pd.DataFrame:
        """Add volatility features (rolling std of returns).

        Args:
            df: Input DataFrame with 'Close' column
            windows: List of window sizes (default: [5, 10, 20])

        Returns:
            DataFrame with volatility features added

        Example:
            df = TimeFeatures.add_volatility_features(df, windows=[5, 20])
            # Adds: Volatility_5, Volatility_20
        """
        df = df.copy()

        if 'Close' not in df.columns:
            raise ValueError("DataFrame must have 'Close' column")

        # Calculate daily returns
        daily_returns = df['Close'].pct_change()

        for window in windows:
            vol_col = f"Volatility_{window}"
            df[vol_col] = daily_returns.rolling(window=window).std() * np.sqrt(252)  # Annualized
            logger.debug(f"Added {vol_col}")

        return df

    @staticmethod
    def add_price_momentum(
        df: pd.DataFrame,
        windows: List[int] = [5, 10, 20]
    ) -> pd.DataFrame:
        """Add price momentum features.

        Momentum is calculated as current price / price N days ago - 1

        Args:
            df: Input DataFrame with 'Close' column
            windows: List of window sizes (default: [5, 10, 20])

        Returns:
            DataFrame with momentum features added

        Example:
            df = TimeFeatures.add_price_momentum(df, windows=[5, 20])
            # Adds: Momentum_5, Momentum_20
        """
        df = df.copy()

        if 'Close' not in df.columns:
            raise ValueError("DataFrame must have 'Close' column")

        for window in windows:
            momentum_col = f"Momentum_{window}"
            df[momentum_col] = (df['Close'] / df['Close'].shift(window)) - 1
            logger.debug(f"Added {momentum_col}")

        return df

    # Master Function
    @staticmethod
    def add_all_time_features(
        df: pd.DataFrame,
        include_calendar: bool = True,
        include_cyclical: bool = True,
        include_markers: bool = True,
        include_lags: bool = True,
        include_diffs: bool = True,
        include_pct_changes: bool = True,
        include_rolling: bool = True,
        include_returns: bool = True,
        include_volatility: bool = True,
        include_momentum: bool = True,
        lag_periods: Optional[List[int]] = None,
        rolling_windows: Optional[List[int]] = None
    ) -> pd.DataFrame:
        """Add all time-based features at once.

        Args:
            df: Input DataFrame with DateTimeIndex
            include_calendar: Include calendar features
            include_cyclical: Include cyclical features
            include_markers: Include date markers
            include_lags: Include lagged features
            include_diffs: Include difference features
            include_pct_changes: Include percentage change features
            include_rolling: Include rolling window features
            include_returns: Include return features
            include_volatility: Include volatility features
            include_momentum: Include momentum features
            lag_periods: Custom lag periods (default: [1, 2, 3, 5])
            rolling_windows: Custom rolling windows (default: [5, 10, 20])

        Returns:
            DataFrame with all selected time features added

        Example:
            # Add all features
            df = TimeFeatures.add_all_time_features(df)

            # Add only specific categories
            df = TimeFeatures.add_all_time_features(
                df,
                include_calendar=True,
                include_lags=True,
                include_rolling=False
            )
        """
        df = df.copy()

        logger.info("Adding all time-based features...")
        initial_cols = len(df.columns)

        if lag_periods is None:
            lag_periods = [1, 2, 3, 5]

        if rolling_windows is None:
            rolling_windows = [5, 10, 20]

        # Calendar features
        if include_calendar:
            df = TimeFeatures.add_calendar_features(df)

        # Cyclical features
        if include_cyclical:
            df = TimeFeatures.add_cyclical_features(df)

        # Date markers
        if include_markers:
            df = TimeFeatures.add_date_markers(df)

        # Lagged features
        if include_lags:
            df = TimeFeatures.add_lagged_features(df, lags=lag_periods)

        # Difference features
        if include_diffs:
            df = TimeFeatures.add_diff_features(df, periods=lag_periods[:3])

        # Percentage change features
        if include_pct_changes:
            df = TimeFeatures.add_pct_change_features(df, periods=lag_periods)

        # Rolling features
        if include_rolling:
            df = TimeFeatures.add_rolling_mean(df, windows=rolling_windows)
            df = TimeFeatures.add_rolling_std(df, windows=rolling_windows)

        # Return features
        if include_returns:
            df = TimeFeatures.add_returns_features(df, periods=lag_periods)

        # Volatility features
        if include_volatility:
            df = TimeFeatures.add_volatility_features(df, windows=rolling_windows)

        # Momentum features
        if include_momentum:
            df = TimeFeatures.add_price_momentum(df, windows=rolling_windows)

        added_cols = len(df.columns) - initial_cols
        logger.info(f"Added {added_cols} time-based feature columns")

        return df

    @staticmethod
    def get_available_features() -> dict:
        """Get list of available time-based features.

        Returns:
            Dictionary categorizing all available features
        """
        return {
            "Calendar Features": [
                "DayOfWeek", "DayName", "Month", "MonthName",
                "Quarter", "Year", "WeekOfYear"
            ],
            "Cyclical Features": [
                "DayOfWeek_sin/cos", "Month_sin/cos", "Quarter_sin/cos"
            ],
            "Date Markers": [
                "IsMonthStart", "IsMonthEnd", "IsQuarterStart",
                "IsQuarterEnd", "IsYearStart", "IsYearEnd"
            ],
            "Lagged Features": [
                "Close_lag_N", "Volume_lag_N"
            ],
            "Difference Features": [
                "Close_diff_N"
            ],
            "Percentage Change": [
                "Close_pct_change_N"
            ],
            "Rolling Statistics": [
                "Close_rolling_mean_N", "Close_rolling_std_N",
                "Close_rolling_min_N", "Close_rolling_max_N"
            ],
            "Market Features": [
                "Returns_N", "Volatility_N", "Momentum_N"
            ]
        }
