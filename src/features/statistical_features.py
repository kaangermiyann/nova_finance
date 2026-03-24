"""Statistical features for stock market data.

This module provides comprehensive statistical feature engineering capabilities
for stock market data analysis and ML models.
"""
from typing import List, Optional, Union
import pandas as pd
import numpy as np
from scipy import stats
from loguru import logger


class StatisticalFeatures:
    """Generate statistical features from stock data.

    Supports features including:
    - Descriptive statistics (mean, median, std, min, max)
    - Distribution features (skewness, kurtosis)
    - Normalization and scaling (z-score, min-max)
    - Rank and percentile features
    - Correlation features
    - Outlier detection features
    """

    # Descriptive Statistics
    @staticmethod
    def add_rolling_statistics(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [10, 20, 50],
        include_mean: bool = True,
        include_median: bool = True,
        include_std: bool = True,
        include_min_max: bool = True
    ) -> pd.DataFrame:
        """Add rolling descriptive statistics.

        Args:
            df: Input DataFrame
            columns: Columns to calculate statistics for (default: ['Close'])
            windows: List of window sizes (default: [10, 20, 50])
            include_mean: Include rolling mean
            include_median: Include rolling median
            include_std: Include rolling standard deviation
            include_min_max: Include rolling min and max

        Returns:
            DataFrame with rolling statistics added

        Example:
            df = StatisticalFeatures.add_rolling_statistics(df, windows=[20, 50])
            # Adds: Close_rolling_mean_20, Close_rolling_median_20, etc.
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                if include_mean:
                    df[f"{col}_rolling_mean_{window}"] = df[col].rolling(window).mean()
                    logger.debug(f"Added {col}_rolling_mean_{window}")

                if include_median:
                    df[f"{col}_rolling_median_{window}"] = df[col].rolling(window).median()
                    logger.debug(f"Added {col}_rolling_median_{window}")

                if include_std:
                    df[f"{col}_rolling_std_{window}"] = df[col].rolling(window).std()
                    logger.debug(f"Added {col}_rolling_std_{window}")

                if include_min_max:
                    df[f"{col}_rolling_min_{window}"] = df[col].rolling(window).min()
                    df[f"{col}_rolling_max_{window}"] = df[col].rolling(window).max()
                    logger.debug(f"Added {col}_rolling_min_{window} and {col}_rolling_max_{window}")

        return df

    # Distribution Features
    @staticmethod
    def add_distribution_features(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [20, 50]
    ) -> pd.DataFrame:
        """Add distribution features (skewness and kurtosis).

        Skewness measures asymmetry of distribution.
        Kurtosis measures "tailedness" of distribution.

        Args:
            df: Input DataFrame
            columns: Columns to calculate for (default: ['Close'])
            windows: List of window sizes (default: [20, 50])

        Returns:
            DataFrame with distribution features added

        Interpretation:
            Skewness:
                > 0: Right-skewed (tail on right)
                < 0: Left-skewed (tail on left)
                ≈ 0: Symmetric
            Kurtosis:
                > 3: Heavy tails (more outliers)
                < 3: Light tails (fewer outliers)
                ≈ 3: Normal distribution

        Example:
            df = StatisticalFeatures.add_distribution_features(df, windows=[20])
            # Adds: Close_skewness_20, Close_kurtosis_20
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                # Skewness
                df[f"{col}_skewness_{window}"] = df[col].rolling(window).skew()
                logger.debug(f"Added {col}_skewness_{window}")

                # Kurtosis
                df[f"{col}_kurtosis_{window}"] = df[col].rolling(window).kurt()
                logger.debug(f"Added {col}_kurtosis_{window}")

        return df

    # Z-Score Features
    @staticmethod
    def add_zscore_features(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [20, 50]
    ) -> pd.DataFrame:
        """Add z-score features (standardized values).

        Z-score = (value - mean) / std
        Measures how many standard deviations away from the mean.

        Args:
            df: Input DataFrame
            columns: Columns to calculate z-scores for (default: ['Close'])
            windows: List of window sizes (default: [20, 50])

        Returns:
            DataFrame with z-score features added

        Interpretation:
            |z| > 2: Potentially unusual value
            |z| > 3: Strong outlier

        Example:
            df = StatisticalFeatures.add_zscore_features(df, windows=[20])
            # Adds: Close_zscore_20
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                rolling_mean = df[col].rolling(window).mean()
                rolling_std = df[col].rolling(window).std()
                df[f"{col}_zscore_{window}"] = (df[col] - rolling_mean) / rolling_std
                logger.debug(f"Added {col}_zscore_{window}")

        return df

    # Percentile and Rank Features
    @staticmethod
    def add_percentile_rank(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [20, 50]
    ) -> pd.DataFrame:
        """Add percentile rank features.

        Percentile rank shows where current value stands relative to
        historical values (0-100 scale).

        Args:
            df: Input DataFrame
            columns: Columns to calculate percentile rank (default: ['Close'])
            windows: List of window sizes (default: [20, 50])

        Returns:
            DataFrame with percentile rank features added

        Interpretation:
            100: Highest value in window
            50: Median value in window
            0: Lowest value in window

        Example:
            df = StatisticalFeatures.add_percentile_rank(df, windows=[20])
            # Adds: Close_percentile_20
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                df[f"{col}_percentile_{window}"] = (
                    df[col].rolling(window)
                    .apply(lambda x: stats.percentileofscore(x, x.iloc[-1]), raw=False)
                )
                logger.debug(f"Added {col}_percentile_{window}")

        return df

    # Normalization Features
    @staticmethod
    def add_minmax_normalized(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [20, 50]
    ) -> pd.DataFrame:
        """Add min-max normalized features.

        Min-max normalization scales values to [0, 1] range within window.
        Normalized = (value - min) / (max - min)

        Args:
            df: Input DataFrame
            columns: Columns to normalize (default: ['Close'])
            windows: List of window sizes (default: [20, 50])

        Returns:
            DataFrame with normalized features added

        Example:
            df = StatisticalFeatures.add_minmax_normalized(df, windows=[20])
            # Adds: Close_minmax_20 (values between 0 and 1)
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                rolling_min = df[col].rolling(window).min()
                rolling_max = df[col].rolling(window).max()
                df[f"{col}_minmax_{window}"] = (
                    (df[col] - rolling_min) / (rolling_max - rolling_min)
                )
                logger.debug(f"Added {col}_minmax_{window}")

        return df

    # Distance from Statistics
    @staticmethod
    def add_distance_from_mean(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [20, 50]
    ) -> pd.DataFrame:
        """Add distance from mean features.

        Measures absolute and percentage distance from rolling mean.

        Args:
            df: Input DataFrame
            columns: Columns to calculate (default: ['Close'])
            windows: List of window sizes (default: [20, 50])

        Returns:
            DataFrame with distance features added

        Example:
            df = StatisticalFeatures.add_distance_from_mean(df, windows=[20])
            # Adds: Close_dist_mean_20, Close_dist_mean_pct_20
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                rolling_mean = df[col].rolling(window).mean()

                # Absolute distance
                df[f"{col}_dist_mean_{window}"] = df[col] - rolling_mean

                # Percentage distance
                df[f"{col}_dist_mean_pct_{window}"] = (
                    (df[col] - rolling_mean) / rolling_mean * 100
                )

                logger.debug(f"Added {col}_dist_mean_{window} features")

        return df

    @staticmethod
    def add_distance_from_extremes(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [20, 50]
    ) -> pd.DataFrame:
        """Add distance from min/max features.

        Measures how close current value is to rolling min/max.

        Args:
            df: Input DataFrame
            columns: Columns to calculate (default: ['Close'])
            windows: List of window sizes (default: [20, 50])

        Returns:
            DataFrame with distance from extremes features

        Example:
            df = StatisticalFeatures.add_distance_from_extremes(df, windows=[20])
            # Adds: Close_dist_max_20, Close_dist_min_20
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                rolling_min = df[col].rolling(window).min()
                rolling_max = df[col].rolling(window).max()

                # Distance from max (negative when below max)
                df[f"{col}_dist_max_{window}"] = df[col] - rolling_max

                # Distance from min (positive when above min)
                df[f"{col}_dist_min_{window}"] = df[col] - rolling_min

                logger.debug(f"Added {col}_dist_max/min_{window}")

        return df

    # Coefficient of Variation
    @staticmethod
    def add_coefficient_of_variation(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [20, 50]
    ) -> pd.DataFrame:
        """Add coefficient of variation features.

        CV = (std / mean) * 100
        Measures relative variability (useful for comparing different scales).

        Args:
            df: Input DataFrame
            columns: Columns to calculate CV for (default: ['Close'])
            windows: List of window sizes (default: [20, 50])

        Returns:
            DataFrame with CV features added

        Interpretation:
            Low CV (<15%): Low volatility
            Medium CV (15-30%): Moderate volatility
            High CV (>30%): High volatility

        Example:
            df = StatisticalFeatures.add_coefficient_of_variation(df, windows=[20])
            # Adds: Close_cv_20
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                rolling_mean = df[col].rolling(window).mean()
                rolling_std = df[col].rolling(window).std()
                df[f"{col}_cv_{window}"] = (rolling_std / rolling_mean) * 100
                logger.debug(f"Added {col}_cv_{window}")

        return df

    # Correlation Features
    @staticmethod
    def add_rolling_correlation(
        df: pd.DataFrame,
        column_pairs: Optional[List[tuple]] = None,
        windows: List[int] = [20, 50]
    ) -> pd.DataFrame:
        """Add rolling correlation features.

        Measures correlation between two columns over rolling window.

        Args:
            df: Input DataFrame
            column_pairs: List of column pairs to correlate
                         (default: [('Close', 'Volume')])
            windows: List of window sizes (default: [20, 50])

        Returns:
            DataFrame with correlation features added

        Interpretation:
            1: Perfect positive correlation
            0: No correlation
            -1: Perfect negative correlation

        Example:
            df = StatisticalFeatures.add_rolling_correlation(
                df,
                column_pairs=[('Close', 'Volume'), ('High', 'Low')],
                windows=[20]
            )
            # Adds: corr_Close_Volume_20, corr_High_Low_20
        """
        df = df.copy()

        if column_pairs is None:
            column_pairs = [('Close', 'Volume')]

        for col1, col2 in column_pairs:
            if col1 not in df.columns or col2 not in df.columns:
                logger.warning(f"Column pair ({col1}, {col2}) not found, skipping")
                continue

            for window in windows:
                corr_col = f"corr_{col1}_{col2}_{window}"
                df[corr_col] = (
                    df[col1].rolling(window).corr(df[col2])
                )
                logger.debug(f"Added {corr_col}")

        return df

    # Quantile Features
    @staticmethod
    def add_rolling_quantiles(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [20, 50],
        quantiles: List[float] = [0.25, 0.75]
    ) -> pd.DataFrame:
        """Add rolling quantile features.

        Args:
            df: Input DataFrame
            columns: Columns to calculate quantiles for (default: ['Close'])
            windows: List of window sizes (default: [20, 50])
            quantiles: List of quantiles to calculate (default: [0.25, 0.75])

        Returns:
            DataFrame with quantile features added

        Example:
            df = StatisticalFeatures.add_rolling_quantiles(
                df,
                windows=[20],
                quantiles=[0.25, 0.5, 0.75]
            )
            # Adds: Close_q25_20, Close_q50_20, Close_q75_20
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                for q in quantiles:
                    q_pct = int(q * 100)
                    df[f"{col}_q{q_pct}_{window}"] = (
                        df[col].rolling(window).quantile(q)
                    )
                    logger.debug(f"Added {col}_q{q_pct}_{window}")

        return df

    # Outlier Detection Features
    @staticmethod
    def add_outlier_flags(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        windows: List[int] = [20, 50],
        threshold: float = 3.0
    ) -> pd.DataFrame:
        """Add outlier detection flags.

        Uses z-score method: |z| > threshold indicates outlier.

        Args:
            df: Input DataFrame
            columns: Columns to detect outliers (default: ['Close'])
            windows: List of window sizes (default: [20, 50])
            threshold: Z-score threshold (default: 3.0)

        Returns:
            DataFrame with outlier flags (0 or 1)

        Example:
            df = StatisticalFeatures.add_outlier_flags(df, threshold=2.5)
            # Adds: Close_outlier_20, Close_outlier_50
        """
        df = df.copy()

        if columns is None:
            columns = ['Close']

        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found, skipping")
                continue

            for window in windows:
                rolling_mean = df[col].rolling(window).mean()
                rolling_std = df[col].rolling(window).std()
                zscore = np.abs((df[col] - rolling_mean) / rolling_std)
                df[f"{col}_outlier_{window}"] = (zscore > threshold).astype(int)
                logger.debug(f"Added {col}_outlier_{window}")

        return df

    # Master Function
    @staticmethod
    def add_all_statistical_features(
        df: pd.DataFrame,
        include_descriptive: bool = True,
        include_distribution: bool = True,
        include_zscore: bool = True,
        include_percentile: bool = True,
        include_normalization: bool = True,
        include_distances: bool = True,
        include_cv: bool = True,
        include_correlation: bool = True,
        include_quantiles: bool = True,
        include_outliers: bool = True,
        windows: Optional[List[int]] = None,
        columns: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """Add all statistical features at once.

        Args:
            df: Input DataFrame
            include_descriptive: Include descriptive statistics
            include_distribution: Include skewness and kurtosis
            include_zscore: Include z-score features
            include_percentile: Include percentile rank
            include_normalization: Include min-max normalization
            include_distances: Include distance features
            include_cv: Include coefficient of variation
            include_correlation: Include correlation features
            include_quantiles: Include quantile features
            include_outliers: Include outlier flags
            windows: Custom window sizes (default: [20, 50])
            columns: Custom columns (default: ['Close'])

        Returns:
            DataFrame with all selected statistical features

        Example:
            # Add all features
            df = StatisticalFeatures.add_all_statistical_features(df)

            # Add only specific categories
            df = StatisticalFeatures.add_all_statistical_features(
                df,
                include_descriptive=True,
                include_zscore=True,
                include_distribution=False
            )
        """
        df = df.copy()

        logger.info("Adding all statistical features...")
        initial_cols = len(df.columns)

        if windows is None:
            windows = [20, 50]

        if columns is None:
            columns = ['Close']

        # Descriptive statistics
        if include_descriptive:
            df = StatisticalFeatures.add_rolling_statistics(
                df, columns=columns, windows=windows
            )

        # Distribution features
        if include_distribution:
            df = StatisticalFeatures.add_distribution_features(
                df, columns=columns, windows=windows
            )

        # Z-score features
        if include_zscore:
            df = StatisticalFeatures.add_zscore_features(
                df, columns=columns, windows=windows
            )

        # Percentile rank
        if include_percentile:
            df = StatisticalFeatures.add_percentile_rank(
                df, columns=columns, windows=windows
            )

        # Normalization
        if include_normalization:
            df = StatisticalFeatures.add_minmax_normalized(
                df, columns=columns, windows=windows
            )

        # Distance features
        if include_distances:
            df = StatisticalFeatures.add_distance_from_mean(
                df, columns=columns, windows=windows
            )
            df = StatisticalFeatures.add_distance_from_extremes(
                df, columns=columns, windows=windows
            )

        # Coefficient of variation
        if include_cv:
            df = StatisticalFeatures.add_coefficient_of_variation(
                df, columns=columns, windows=windows
            )

        # Correlation features
        if include_correlation and 'Volume' in df.columns:
            df = StatisticalFeatures.add_rolling_correlation(
                df, windows=windows
            )

        # Quantile features
        if include_quantiles:
            df = StatisticalFeatures.add_rolling_quantiles(
                df, columns=columns, windows=windows
            )

        # Outlier flags
        if include_outliers:
            df = StatisticalFeatures.add_outlier_flags(
                df, columns=columns, windows=windows
            )

        added_cols = len(df.columns) - initial_cols
        logger.info(f"Added {added_cols} statistical feature columns")

        return df

    @staticmethod
    def get_available_features() -> dict:
        """Get list of available statistical features.

        Returns:
            Dictionary categorizing all available features
        """
        return {
            "Descriptive Statistics": [
                "rolling_mean", "rolling_median", "rolling_std",
                "rolling_min", "rolling_max"
            ],
            "Distribution": [
                "skewness", "kurtosis"
            ],
            "Standardization": [
                "zscore", "minmax_normalized"
            ],
            "Ranking": [
                "percentile_rank"
            ],
            "Distance Metrics": [
                "dist_mean", "dist_mean_pct",
                "dist_max", "dist_min"
            ],
            "Variability": [
                "coefficient_of_variation"
            ],
            "Correlation": [
                "rolling_correlation"
            ],
            "Quantiles": [
                "q25", "q50", "q75"
            ],
            "Outlier Detection": [
                "outlier_flags"
            ]
        }
