"""Data cleaning utilities for stock market data."""
from typing import List, Literal, Optional, Union
import pandas as pd
import numpy as np
from loguru import logger


class DataCleaner:
    """Utilities for cleaning stock market data."""

    @staticmethod
    def remove_duplicates(
        df: pd.DataFrame,
        subset: Optional[List[str]] = None,
        keep: Literal["first", "last", False] = "first",
    ) -> pd.DataFrame:
        """Remove duplicate rows from DataFrame.

        Args:
            df: Input DataFrame
            subset: Column labels to consider for identifying duplicates.
                   If None, uses all columns.
            keep: Which duplicates to keep:
                  - 'first': Keep first occurrence
                  - 'last': Keep last occurrence
                  - False: Drop all duplicates

        Returns:
            DataFrame with duplicates removed

        Raises:
            ValueError: If DataFrame is empty or None
        """
        if df is None or df.empty:
            raise ValueError("DataFrame cannot be None or empty")

        initial_count = len(df)
        df_cleaned = df.drop_duplicates(subset=subset, keep=keep)
        removed_count = initial_count - len(df_cleaned)

        if removed_count > 0:
            logger.info(f"Removed {removed_count} duplicate rows")
        else:
            logger.debug("No duplicates found")

        return df_cleaned

    @staticmethod
    def handle_missing_values(
        df: pd.DataFrame,
        strategy: Literal["drop", "ffill", "bfill", "interpolate", "mean", "zero"] = "drop",
        columns: Optional[List[str]] = None,
        threshold: Optional[float] = None,
    ) -> pd.DataFrame:
        """Handle missing values in DataFrame.

        Args:
            df: Input DataFrame
            strategy: Strategy for handling missing values:
                     - 'drop': Drop rows with missing values
                     - 'ffill': Forward fill (use previous value)
                     - 'bfill': Backward fill (use next value)
                     - 'interpolate': Linear interpolation
                     - 'mean': Fill with column mean
                     - 'zero': Fill with zero
            columns: Specific columns to process. If None, process all columns.
            threshold: For 'drop' strategy, drop rows where at least this
                      fraction of values are non-null (0.0 to 1.0)

        Returns:
            DataFrame with missing values handled

        Raises:
            ValueError: If DataFrame is empty, None, or invalid strategy
        """
        if df is None or df.empty:
            raise ValueError("DataFrame cannot be None or empty")

        if strategy not in ["drop", "ffill", "bfill", "interpolate", "mean", "zero"]:
            raise ValueError(f"Invalid strategy: {strategy}")

        df_cleaned = df.copy()
        target_columns = columns if columns else df_cleaned.columns.tolist()

        # Count missing values before cleaning
        missing_before = df_cleaned[target_columns].isnull().sum().sum()

        if strategy == "drop":
            if threshold is not None:
                df_cleaned = df_cleaned.dropna(thresh=int(len(df_cleaned.columns) * threshold))
            else:
                df_cleaned = df_cleaned.dropna(subset=target_columns)
            logger.info(f"Dropped {len(df) - len(df_cleaned)} rows with missing values")

        elif strategy == "ffill":
            df_cleaned[target_columns] = df_cleaned[target_columns].fillna(method="ffill")
            logger.info(f"Forward filled {missing_before} missing values")

        elif strategy == "bfill":
            df_cleaned[target_columns] = df_cleaned[target_columns].fillna(method="bfill")
            logger.info(f"Backward filled {missing_before} missing values")

        elif strategy == "interpolate":
            df_cleaned[target_columns] = df_cleaned[target_columns].interpolate(method="linear")
            logger.info(f"Interpolated {missing_before} missing values")

        elif strategy == "mean":
            for col in target_columns:
                if pd.api.types.is_numeric_dtype(df_cleaned[col]):
                    df_cleaned[col] = df_cleaned[col].fillna(df_cleaned[col].mean())
            logger.info(f"Filled {missing_before} missing values with column means")

        elif strategy == "zero":
            df_cleaned[target_columns] = df_cleaned[target_columns].fillna(0)
            logger.info(f"Filled {missing_before} missing values with zero")

        return df_cleaned

    @staticmethod
    def remove_outliers(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        method: Literal["iqr", "zscore"] = "iqr",
        threshold: float = 1.5,
    ) -> pd.DataFrame:
        """Remove outliers from DataFrame.

        Args:
            df: Input DataFrame
            columns: Columns to check for outliers. If None, check all numeric columns.
            method: Outlier detection method:
                   - 'iqr': Interquartile Range method
                   - 'zscore': Z-score method
            threshold: Threshold for outlier detection:
                      - For IQR: multiplier for IQR (default: 1.5)
                      - For Z-score: number of standard deviations (default: 3.0)

        Returns:
            DataFrame with outliers removed

        Raises:
            ValueError: If DataFrame is empty, None, or invalid method
        """
        if df is None or df.empty:
            raise ValueError("DataFrame cannot be None or empty")

        if method not in ["iqr", "zscore"]:
            raise ValueError(f"Invalid method: {method}")

        df_cleaned = df.copy()

        # Select numeric columns
        if columns is None:
            columns = df_cleaned.select_dtypes(include=[np.number]).columns.tolist()
        else:
            # Validate columns are numeric
            for col in columns:
                if col not in df_cleaned.columns:
                    raise ValueError(f"Column '{col}' not found in DataFrame")
                if not pd.api.types.is_numeric_dtype(df_cleaned[col]):
                    raise ValueError(f"Column '{col}' is not numeric")

        if not columns:
            logger.warning("No numeric columns found for outlier removal")
            return df_cleaned

        initial_count = len(df_cleaned)
        outlier_mask = pd.Series([False] * len(df_cleaned), index=df_cleaned.index)

        if method == "iqr":
            for col in columns:
                Q1 = df_cleaned[col].quantile(0.25)
                Q3 = df_cleaned[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR

                col_outliers = (df_cleaned[col] < lower_bound) | (df_cleaned[col] > upper_bound)
                outlier_mask = outlier_mask | col_outliers

        elif method == "zscore":
            for col in columns:
                z_scores = np.abs((df_cleaned[col] - df_cleaned[col].mean()) / df_cleaned[col].std())
                col_outliers = z_scores > threshold
                outlier_mask = outlier_mask | col_outliers

        df_cleaned = df_cleaned[~outlier_mask]
        removed_count = initial_count - len(df_cleaned)

        if removed_count > 0:
            logger.info(f"Removed {removed_count} outlier rows using {method} method")
        else:
            logger.debug("No outliers found")

        return df_cleaned

    @staticmethod
    def clean_stock_data(
        df: pd.DataFrame,
        remove_dups: bool = True,
        handle_missing: bool = True,
        missing_strategy: Literal["drop", "ffill", "bfill", "interpolate"] = "ffill",
        remove_outliers: bool = False,
        outlier_method: Literal["iqr", "zscore"] = "iqr",
        outlier_threshold: float = 1.5,
    ) -> pd.DataFrame:
        """Complete cleaning pipeline for stock data.

        Args:
            df: Input stock DataFrame
            remove_dups: Whether to remove duplicates
            handle_missing: Whether to handle missing values
            missing_strategy: Strategy for handling missing values
            remove_outliers: Whether to remove outliers
            outlier_method: Method for outlier detection
            outlier_threshold: Threshold for outlier detection

        Returns:
            Cleaned DataFrame

        Raises:
            ValueError: If DataFrame is empty or None
        """
        if df is None or df.empty:
            raise ValueError("DataFrame cannot be None or empty")

        logger.info(f"Starting data cleaning pipeline. Initial rows: {len(df)}")
        df_cleaned = df.copy()

        # Step 1: Remove duplicates
        if remove_dups:
            df_cleaned = DataCleaner.remove_duplicates(df_cleaned)

        # Step 2: Handle missing values
        if handle_missing:
            df_cleaned = DataCleaner.handle_missing_values(
                df_cleaned,
                strategy=missing_strategy
            )

        # Step 3: Remove outliers
        if remove_outliers:
            # Only remove outliers from OHLCV columns, not Symbol or dates
            price_columns = ["Open", "High", "Low", "Close", "Volume"]
            available_columns = [col for col in price_columns if col in df_cleaned.columns]

            if available_columns:
                df_cleaned = DataCleaner.remove_outliers(
                    df_cleaned,
                    columns=available_columns,
                    method=outlier_method,
                    threshold=outlier_threshold
                )

        logger.info(f"Data cleaning complete. Final rows: {len(df_cleaned)}")
        return df_cleaned
