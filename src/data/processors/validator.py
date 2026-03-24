"""Data validation utilities for stock market data."""
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np
from loguru import logger


class ValidationError(Exception):
    """Custom exception for data validation errors."""
    pass


class DataValidator:
    """Utilities for validating stock market data."""

    REQUIRED_OHLCV_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]
    PRICE_COLUMNS = ["Open", "High", "Low", "Close"]

    @staticmethod
    def validate_stock_data(
        df: pd.DataFrame,
        required_columns: Optional[List[str]] = None,
        check_ohlc_relationship: bool = True,
        check_positive_volume: bool = True,
        check_positive_prices: bool = True,
        raise_on_error: bool = True,
    ) -> Tuple[bool, List[str]]:
        """Validate stock data DataFrame.

        Args:
            df: Input DataFrame to validate
            required_columns: List of required columns. If None, uses REQUIRED_OHLCV_COLUMNS.
            check_ohlc_relationship: Check if High >= Low and High >= Open, Close
            check_positive_volume: Check if Volume is positive
            check_positive_prices: Check if all prices are positive
            raise_on_error: If True, raise ValidationError on failure

        Returns:
            Tuple of (is_valid, list_of_error_messages)

        Raises:
            ValidationError: If validation fails and raise_on_error is True
        """
        errors = []

        # Check DataFrame is not None or empty
        if df is None:
            errors.append("DataFrame is None")
        elif df.empty:
            errors.append("DataFrame is empty")
        else:
            # Check required columns
            if required_columns is None:
                required_columns = DataValidator.REQUIRED_OHLCV_COLUMNS

            missing_columns = set(required_columns) - set(df.columns)
            if missing_columns:
                errors.append(f"Missing required columns: {missing_columns}")

            # If we have the required columns, perform additional checks
            if not missing_columns:
                # Check data types
                for col in DataValidator.PRICE_COLUMNS:
                    if col in df.columns and not pd.api.types.is_numeric_dtype(df[col]):
                        errors.append(f"Column '{col}' is not numeric")

                if "Volume" in df.columns and not pd.api.types.is_numeric_dtype(df["Volume"]):
                    errors.append("Column 'Volume' is not numeric")

                # Check for null values
                null_counts = df[required_columns].isnull().sum()
                for col, count in null_counts.items():
                    if count > 0:
                        errors.append(f"Column '{col}' has {count} null values")

                # Check positive prices
                if check_positive_prices:
                    for col in DataValidator.PRICE_COLUMNS:
                        if col in df.columns:
                            negative_prices = (df[col] <= 0).sum()
                            if negative_prices > 0:
                                errors.append(
                                    f"Column '{col}' has {negative_prices} non-positive values"
                                )

                # Check positive volume
                if check_positive_volume and "Volume" in df.columns:
                    negative_volumes = (df["Volume"] < 0).sum()
                    if negative_volumes > 0:
                        errors.append(f"Volume has {negative_volumes} negative values")

                # Check OHLC relationships
                if check_ohlc_relationship:
                    required_price_cols = ["Open", "High", "Low", "Close"]
                    if all(col in df.columns for col in required_price_cols):
                        # High should be >= Low
                        high_low_violations = (df["High"] < df["Low"]).sum()
                        if high_low_violations > 0:
                            errors.append(
                                f"{high_low_violations} rows where High < Low"
                            )

                        # High should be >= Open
                        high_open_violations = (df["High"] < df["Open"]).sum()
                        if high_open_violations > 0:
                            errors.append(
                                f"{high_open_violations} rows where High < Open"
                            )

                        # High should be >= Close
                        high_close_violations = (df["High"] < df["Close"]).sum()
                        if high_close_violations > 0:
                            errors.append(
                                f"{high_close_violations} rows where High < Close"
                            )

                        # Low should be <= Open
                        low_open_violations = (df["Low"] > df["Open"]).sum()
                        if low_open_violations > 0:
                            errors.append(
                                f"{low_open_violations} rows where Low > Open"
                            )

                        # Low should be <= Close
                        low_close_violations = (df["Low"] > df["Close"]).sum()
                        if low_close_violations > 0:
                            errors.append(
                                f"{low_close_violations} rows where Low > Close"
                            )

        is_valid = len(errors) == 0

        if errors:
            error_message = "; ".join(errors)
            logger.error(f"Data validation failed: {error_message}")

            if raise_on_error:
                raise ValidationError(error_message)
        else:
            logger.info("Data validation passed")

        return is_valid, errors

    @staticmethod
    def validate_date_range(
        start_date: datetime,
        end_date: datetime,
        max_range_days: Optional[int] = None,
        allow_future: bool = False,
        raise_on_error: bool = True,
    ) -> Tuple[bool, List[str]]:
        """Validate date range.

        Args:
            start_date: Start date
            end_date: End date
            max_range_days: Maximum allowed range in days
            allow_future: Whether to allow future dates
            raise_on_error: If True, raise ValidationError on failure

        Returns:
            Tuple of (is_valid, list_of_error_messages)

        Raises:
            ValidationError: If validation fails and raise_on_error is True
        """
        errors = []

        # Check dates are not None
        if start_date is None:
            errors.append("start_date is None")
        if end_date is None:
            errors.append("end_date is None")

        if not errors:
            # Convert to datetime if needed
            if isinstance(start_date, str):
                try:
                    start_date = pd.to_datetime(start_date)
                except Exception as e:
                    errors.append(f"Invalid start_date format: {e}")

            if isinstance(end_date, str):
                try:
                    end_date = pd.to_datetime(end_date)
                except Exception as e:
                    errors.append(f"Invalid end_date format: {e}")

        if not errors:
            # Check start_date <= end_date
            if start_date > end_date:
                errors.append(
                    f"start_date ({start_date}) is after end_date ({end_date})"
                )

            # Check future dates
            if not allow_future:
                now = pd.Timestamp.now()
                if start_date > now:
                    errors.append(
                        f"start_date ({start_date}) is in the future"
                    )
                if end_date > now:
                    errors.append(
                        f"end_date ({end_date}) is in the future"
                    )

            # Check max range
            if max_range_days is not None:
                date_diff = (end_date - start_date).days
                if date_diff > max_range_days:
                    errors.append(
                        f"Date range ({date_diff} days) exceeds maximum "
                        f"allowed ({max_range_days} days)"
                    )

        is_valid = len(errors) == 0

        if errors:
            error_message = "; ".join(errors)
            logger.error(f"Date range validation failed: {error_message}")

            if raise_on_error:
                raise ValidationError(error_message)
        else:
            logger.info(
                f"Date range validation passed: {start_date} to {end_date}"
            )

        return is_valid, errors

    @staticmethod
    def validate_data_types(
        df: pd.DataFrame,
        expected_types: Dict[str, type],
        raise_on_error: bool = True,
    ) -> Tuple[bool, List[str]]:
        """Validate DataFrame column data types.

        Args:
            df: Input DataFrame
            expected_types: Dictionary mapping column names to expected types
            raise_on_error: If True, raise ValidationError on failure

        Returns:
            Tuple of (is_valid, list_of_error_messages)

        Raises:
            ValidationError: If validation fails and raise_on_error is True
        """
        errors = []

        if df is None or df.empty:
            errors.append("DataFrame is None or empty")
        else:
            for col, expected_type in expected_types.items():
                if col not in df.columns:
                    errors.append(f"Column '{col}' not found in DataFrame")
                else:
                    actual_dtype = df[col].dtype

                    # Handle different type specifications
                    if expected_type in [int, np.int64, np.int32]:
                        if not pd.api.types.is_integer_dtype(actual_dtype):
                            errors.append(
                                f"Column '{col}' expected integer, got {actual_dtype}"
                            )
                    elif expected_type in [float, np.float64, np.float32]:
                        if not pd.api.types.is_float_dtype(actual_dtype):
                            errors.append(
                                f"Column '{col}' expected float, got {actual_dtype}"
                            )
                    elif expected_type in [str, object]:
                        if not pd.api.types.is_object_dtype(actual_dtype):
                            errors.append(
                                f"Column '{col}' expected object/string, got {actual_dtype}"
                            )
                    elif expected_type == datetime:
                        if not pd.api.types.is_datetime64_any_dtype(actual_dtype):
                            errors.append(
                                f"Column '{col}' expected datetime, got {actual_dtype}"
                            )

        is_valid = len(errors) == 0

        if errors:
            error_message = "; ".join(errors)
            logger.error(f"Data type validation failed: {error_message}")

            if raise_on_error:
                raise ValidationError(error_message)
        else:
            logger.info("Data type validation passed")

        return is_valid, errors

    @staticmethod
    def validate_no_duplicates(
        df: pd.DataFrame,
        subset: Optional[List[str]] = None,
        raise_on_error: bool = True,
    ) -> Tuple[bool, List[str]]:
        """Validate that DataFrame has no duplicate rows.

        Args:
            df: Input DataFrame
            subset: Column labels to consider for identifying duplicates
            raise_on_error: If True, raise ValidationError on failure

        Returns:
            Tuple of (is_valid, list_of_error_messages)

        Raises:
            ValidationError: If validation fails and raise_on_error is True
        """
        errors = []

        if df is None or df.empty:
            errors.append("DataFrame is None or empty")
        else:
            duplicate_count = df.duplicated(subset=subset).sum()
            if duplicate_count > 0:
                errors.append(f"Found {duplicate_count} duplicate rows")

        is_valid = len(errors) == 0

        if errors:
            error_message = "; ".join(errors)
            logger.error(f"Duplicate validation failed: {error_message}")

            if raise_on_error:
                raise ValidationError(error_message)
        else:
            logger.info("No duplicates found")

        return is_valid, errors

    @staticmethod
    def validate_index_sorted(
        df: pd.DataFrame,
        ascending: bool = True,
        raise_on_error: bool = True,
    ) -> Tuple[bool, List[str]]:
        """Validate that DataFrame index is sorted.

        Args:
            df: Input DataFrame
            ascending: Whether index should be ascending
            raise_on_error: If True, raise ValidationError on failure

        Returns:
            Tuple of (is_valid, list_of_error_messages)

        Raises:
            ValidationError: If validation fails and raise_on_error is True
        """
        errors = []

        if df is None or df.empty:
            errors.append("DataFrame is None or empty")
        elif len(df) > 1:
            is_sorted = df.index.is_monotonic_increasing if ascending else df.index.is_monotonic_decreasing
            if not is_sorted:
                order = "ascending" if ascending else "descending"
                errors.append(f"Index is not sorted in {order} order")

        is_valid = len(errors) == 0

        if errors:
            error_message = "; ".join(errors)
            logger.error(f"Index sort validation failed: {error_message}")

            if raise_on_error:
                raise ValidationError(error_message)
        else:
            logger.info("Index is properly sorted")

        return is_valid, errors
