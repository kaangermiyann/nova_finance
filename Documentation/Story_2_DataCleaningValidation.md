# 🧹 Story #2: Data Cleaning & Validation

> Comprehensive tools for cleaning and validating stock market data

**Status:** ✅ **COMPLETE**
**Module:** `src.data.processors`
**Tests:** 81 tests | Coverage: ~90%

---

## 📋 Table of Contents

- [Overview](#overview)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [DataCleaner API](#datacleaner-api)
- [DataValidator API](#datavalidator-api)
- [Usage Examples](#usage-examples)
- [Error Handling](#error-handling)
- [Testing](#testing)
- [Best Practices](#best-practices)

---

## 🎯 Overview

The Data Cleaning & Validation module provides robust tools for ensuring data quality:

### DataCleaner Features
✅ Remove duplicate rows
✅ Handle missing values (6 strategies)
✅ Remove outliers (IQR & Z-score)
✅ Complete cleaning pipeline

### DataValidator Features
✅ Stock data validation (OHLC rules)
✅ Date range validation
✅ Data type validation
✅ Duplicate detection
✅ Index sorting validation

---

## 📦 Installation

```bash
pip install pandas numpy loguru
```

---

## 🚀 Quick Start

### Data Cleaning

```python
from src.data.processors import DataCleaner

# Complete cleaning pipeline
df_clean = DataCleaner.clean_stock_data(
    df,
    remove_dups=True,
    handle_missing=True,
    missing_strategy="ffill",
    remove_outliers=True
)
```

### Data Validation

```python
from src.data.processors import DataValidator, ValidationError

# Validate stock data
try:
    is_valid, errors = DataValidator.validate_stock_data(df)
    if not is_valid:
        print(f"Validation errors: {errors}")
except ValidationError as e:
    print(f"Validation failed: {e}")
```

---

## 🧹 DataCleaner API

### Class: `DataCleaner`

Static utility class for data cleaning operations.

---

#### Method: `remove_duplicates`

Remove duplicate rows from DataFrame.

```python
@staticmethod
def remove_duplicates(
    df: pd.DataFrame,
    subset: Optional[List[str]] = None,
    keep: Literal["first", "last", False] = "first"
) -> pd.DataFrame
```

**Parameters:**
- `df`: Input DataFrame
- `subset`: Columns to consider for duplicates (None = all columns)
- `keep`: Which duplicates to keep
  - `"first"`: Keep first occurrence
  - `"last"`: Keep last occurrence
  - `False`: Drop all duplicates

**Returns:**
- DataFrame with duplicates removed

**Example:**
```python
# Remove exact duplicates
df_clean = DataCleaner.remove_duplicates(df)

# Remove duplicates based on date only
df_clean = DataCleaner.remove_duplicates(df, subset=["Date"])

# Keep last occurrence
df_clean = DataCleaner.remove_duplicates(df, keep="last")

# Drop all duplicates
df_clean = DataCleaner.remove_duplicates(df, keep=False)
```

---

#### Method: `handle_missing_values`

Handle missing values using various strategies.

```python
@staticmethod
def handle_missing_values(
    df: pd.DataFrame,
    strategy: Literal["drop", "ffill", "bfill", "interpolate", "mean", "zero"] = "drop",
    columns: Optional[List[str]] = None,
    threshold: Optional[float] = None
) -> pd.DataFrame
```

**Parameters:**
- `df`: Input DataFrame
- `strategy`: Strategy for handling missing values
  - `"drop"`: Drop rows with missing values
  - `"ffill"`: Forward fill (use previous value)
  - `"bfill"`: Backward fill (use next value)
  - `"interpolate"`: Linear interpolation
  - `"mean"`: Fill with column mean
  - `"zero"`: Fill with zero
- `columns`: Specific columns to process (None = all)
- `threshold`: For 'drop', minimum fraction of non-null values

**Returns:**
- DataFrame with missing values handled

**Examples:**

**1. Drop Strategy**
```python
# Drop any rows with missing values
df_clean = DataCleaner.handle_missing_values(df, strategy="drop")

# Drop rows with less than 80% non-null values
df_clean = DataCleaner.handle_missing_values(
    df,
    strategy="drop",
    threshold=0.8
)
```

**2. Forward Fill**
```python
# Fill missing values with previous value
df_clean = DataCleaner.handle_missing_values(df, strategy="ffill")

# Example:
# Before: [100, NaN, NaN, 104]
# After:  [100, 100, 100, 104]
```

**3. Interpolation**
```python
# Linear interpolation
df_clean = DataCleaner.handle_missing_values(df, strategy="interpolate")

# Example:
# Before: [100, NaN, NaN, 104]
# After:  [100, 101.33, 102.67, 104]
```

**4. Specific Columns**
```python
# Only fill Close and Volume columns
df_clean = DataCleaner.handle_missing_values(
    df,
    strategy="mean",
    columns=["Close", "Volume"]
)
```

---

#### Method: `remove_outliers`

Remove outlier rows using statistical methods.

```python
@staticmethod
def remove_outliers(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None,
    method: Literal["iqr", "zscore"] = "iqr",
    threshold: float = 1.5
) -> pd.DataFrame
```

**Parameters:**
- `df`: Input DataFrame
- `columns`: Columns to check (None = all numeric)
- `method`: Outlier detection method
  - `"iqr"`: Interquartile Range method
  - `"zscore"`: Z-score method
- `threshold`: Detection threshold
  - IQR: multiplier for IQR (default: 1.5)
  - Z-score: number of standard deviations (default: 3.0)

**Returns:**
- DataFrame with outliers removed

**Examples:**

**1. IQR Method**
```python
# Remove outliers using IQR method
df_clean = DataCleaner.remove_outliers(df, method="iqr", threshold=1.5)

# How it works:
# Q1 = 25th percentile
# Q3 = 75th percentile
# IQR = Q3 - Q1
# Lower bound = Q1 - 1.5 * IQR
# Upper bound = Q3 + 1.5 * IQR
# Remove rows outside bounds
```

**2. Z-score Method**
```python
# Remove outliers using Z-score
df_clean = DataCleaner.remove_outliers(df, method="zscore", threshold=3.0)

# How it works:
# Z-score = (value - mean) / std
# Remove rows where |Z-score| > 3.0
```

**3. Specific Columns**
```python
# Only check Close price for outliers
df_clean = DataCleaner.remove_outliers(
    df,
    columns=["Close"],
    method="iqr",
    threshold=2.0  # More lenient
)
```

---

#### Method: `clean_stock_data`

Complete cleaning pipeline for stock data.

```python
@staticmethod
def clean_stock_data(
    df: pd.DataFrame,
    remove_dups: bool = True,
    handle_missing: bool = True,
    missing_strategy: Literal["drop", "ffill", "bfill", "interpolate"] = "ffill",
    remove_outliers: bool = False,
    outlier_method: Literal["iqr", "zscore"] = "iqr",
    outlier_threshold: float = 1.5
) -> pd.DataFrame
```

**Parameters:**
- `df`: Input stock DataFrame
- `remove_dups`: Whether to remove duplicates
- `handle_missing`: Whether to handle missing values
- `missing_strategy`: Strategy for missing values
- `remove_outliers`: Whether to remove outliers
- `outlier_method`: Outlier detection method
- `outlier_threshold`: Outlier threshold

**Returns:**
- Cleaned DataFrame

**Example:**
```python
# Recommended cleaning pipeline
df_clean = DataCleaner.clean_stock_data(
    df,
    remove_dups=True,
    handle_missing=True,
    missing_strategy="ffill",  # Forward fill for time series
    remove_outliers=True,
    outlier_method="iqr",
    outlier_threshold=1.5
)

print(f"Cleaned: {len(df)} → {len(df_clean)} rows")
```

---

## ✅ DataValidator API

### Class: `DataValidator`

Static utility class for data validation.

### Custom Exception: `ValidationError`

Raised when validation fails (if `raise_on_error=True`).

---

#### Method: `validate_stock_data`

Comprehensive validation for stock market data.

```python
@staticmethod
def validate_stock_data(
    df: pd.DataFrame,
    required_columns: Optional[List[str]] = None,
    check_ohlc_relationship: bool = True,
    check_positive_volume: bool = True,
    check_positive_prices: bool = True,
    raise_on_error: bool = True
) -> Tuple[bool, List[str]]
```

**Parameters:**
- `df`: DataFrame to validate
- `required_columns`: Required columns (default: OHLCV)
- `check_ohlc_relationship`: Validate OHLC relationships
- `check_positive_volume`: Check volume > 0
- `check_positive_prices`: Check prices > 0
- `raise_on_error`: Raise ValidationError if invalid

**Returns:**
- `(is_valid, errors)`: Tuple of validation result and error list

**Validation Rules:**
1. Required columns present
2. Numeric data types for OHLCV
3. No null values
4. Positive prices (if enabled)
5. Positive volume (if enabled)
6. OHLC relationships (if enabled):
   - High ≥ Low
   - High ≥ Open
   - High ≥ Close
   - Low ≤ Open
   - Low ≤ Close

**Examples:**

**1. Basic Validation**
```python
try:
    DataValidator.validate_stock_data(df, raise_on_error=True)
    print("✅ Data is valid")
except ValidationError as e:
    print(f"❌ Validation failed: {e}")
```

**2. Get Error List**
```python
is_valid, errors = DataValidator.validate_stock_data(
    df,
    raise_on_error=False
)

if not is_valid:
    print("Validation errors:")
    for error in errors:
        print(f"  - {error}")
```

**3. Selective Validation**
```python
# Skip OHLC relationship checks
is_valid, errors = DataValidator.validate_stock_data(
    df,
    check_ohlc_relationship=False,
    raise_on_error=False
)

# Only check required columns
is_valid, errors = DataValidator.validate_stock_data(
    df,
    check_ohlc_relationship=False,
    check_positive_volume=False,
    check_positive_prices=False,
    raise_on_error=False
)
```

---

#### Method: `validate_date_range`

Validate date range constraints.

```python
@staticmethod
def validate_date_range(
    start_date: datetime,
    end_date: datetime,
    max_range_days: Optional[int] = None,
    allow_future: bool = False,
    raise_on_error: bool = True
) -> Tuple[bool, List[str]]
```

**Parameters:**
- `start_date`: Start date
- `end_date`: End date
- `max_range_days`: Maximum allowed range in days
- `allow_future`: Whether to allow future dates
- `raise_on_error`: Raise ValidationError if invalid

**Returns:**
- `(is_valid, errors)`: Validation result and errors

**Examples:**
```python
from datetime import datetime

# Valid range
is_valid, errors = DataValidator.validate_date_range(
    datetime(2024, 1, 1),
    datetime(2024, 12, 31),
    raise_on_error=False
)

# With max range constraint (1 year = 365 days)
is_valid, errors = DataValidator.validate_date_range(
    datetime(2024, 1, 1),
    datetime(2024, 12, 31),
    max_range_days=365,
    raise_on_error=False
)

# Allow future dates
is_valid, errors = DataValidator.validate_date_range(
    datetime.now(),
    datetime(2025, 12, 31),
    allow_future=True,
    raise_on_error=False
)
```

---

#### Method: `validate_data_types`

Validate DataFrame column data types.

```python
@staticmethod
def validate_data_types(
    df: pd.DataFrame,
    expected_types: Dict[str, type],
    raise_on_error: bool = True
) -> Tuple[bool, List[str]]
```

**Example:**
```python
expected_types = {
    "Open": float,
    "High": float,
    "Low": float,
    "Close": float,
    "Volume": int,
    "Symbol": str,
}

is_valid, errors = DataValidator.validate_data_types(
    df,
    expected_types,
    raise_on_error=False
)
```

---

#### Method: `validate_no_duplicates`

Validate that DataFrame has no duplicates.

```python
@staticmethod
def validate_no_duplicates(
    df: pd.DataFrame,
    subset: Optional[List[str]] = None,
    raise_on_error: bool = True
) -> Tuple[bool, List[str]]
```

**Example:**
```python
# Check for any duplicate rows
is_valid, errors = DataValidator.validate_no_duplicates(df)

# Check for duplicate dates only
is_valid, errors = DataValidator.validate_no_duplicates(
    df,
    subset=["Date"],
    raise_on_error=False
)
```

---

#### Method: `validate_index_sorted`

Validate that DataFrame index is sorted.

```python
@staticmethod
def validate_index_sorted(
    df: pd.DataFrame,
    ascending: bool = True,
    raise_on_error: bool = True
) -> Tuple[bool, List[str]]
```

**Example:**
```python
# Check ascending order (for time series)
is_valid, errors = DataValidator.validate_index_sorted(
    df,
    ascending=True,
    raise_on_error=False
)
```

---

## 💡 Usage Examples

### Example 1: Complete Data Quality Pipeline

```python
from src.data.processors import DataCleaner, DataValidator, ValidationError
from loguru import logger

def ensure_data_quality(df, symbol="UNKNOWN"):
    """Complete data quality pipeline."""

    logger.info(f"Starting quality check for {symbol}")
    logger.info(f"Initial rows: {len(df)}")

    # Step 1: Initial validation
    is_valid, errors = DataValidator.validate_stock_data(
        df,
        raise_on_error=False
    )

    if not is_valid:
        logger.warning(f"Initial validation failed: {errors}")

    # Step 2: Clean data
    df_clean = DataCleaner.clean_stock_data(
        df,
        remove_dups=True,
        handle_missing=True,
        missing_strategy="interpolate",
        remove_outliers=True,
        outlier_method="iqr",
        outlier_threshold=1.5
    )

    logger.info(f"After cleaning: {len(df_clean)} rows ({len(df_clean)/len(df)*100:.1f}% retained)")

    # Step 3: Final validation
    try:
        DataValidator.validate_stock_data(df_clean, raise_on_error=True)
        logger.info(f"✅ Final validation passed for {symbol}")
        return df_clean
    except ValidationError as e:
        logger.error(f"❌ Final validation failed: {e}")
        return None

# Usage
df_quality = ensure_data_quality(df, symbol="AAPL")
```

---

### Example 2: Custom Cleaning Strategy

```python
from src.data.processors import DataCleaner

def custom_clean(df):
    """Custom cleaning with multiple steps."""

    # Step 1: Remove duplicates (keep last)
    df = DataCleaner.remove_duplicates(df, keep="last")

    # Step 2: Handle missing prices with forward fill
    df = DataCleaner.handle_missing_values(
        df,
        strategy="ffill",
        columns=["Open", "High", "Low", "Close"]
    )

    # Step 3: Handle missing volume with zero
    df = DataCleaner.handle_missing_values(
        df,
        strategy="zero",
        columns=["Volume"]
    )

    # Step 4: Remove extreme outliers (strict)
    df = DataCleaner.remove_outliers(
        df,
        method="zscore",
        threshold=3.0
    )

    return df

df_clean = custom_clean(df)
```

---

### Example 3: Validation Report

```python
from src.data.processors import DataValidator

def generate_validation_report(df):
    """Generate comprehensive validation report."""

    report = {}

    # Check stock data
    is_valid, errors = DataValidator.validate_stock_data(
        df,
        raise_on_error=False
    )
    report['stock_data'] = {
        'valid': is_valid,
        'errors': errors
    }

    # Check duplicates
    is_valid, errors = DataValidator.validate_no_duplicates(
        df,
        raise_on_error=False
    )
    report['duplicates'] = {
        'valid': is_valid,
        'errors': errors
    }

    # Check index sorted
    is_valid, errors = DataValidator.validate_index_sorted(
        df,
        raise_on_error=False
    )
    report['sorted'] = {
        'valid': is_valid,
        'errors': errors
    }

    # Print report
    print("=" * 50)
    print("VALIDATION REPORT")
    print("=" * 50)

    for check, result in report.items():
        status = "✅ PASS" if result['valid'] else "❌ FAIL"
        print(f"{check.upper()}: {status}")
        if result['errors']:
            for error in result['errors']:
                print(f"  - {error}")

    return report

# Usage
report = generate_validation_report(df)
```

---

## ⚠️ Error Handling

### Handling ValidationError

```python
from src.data.processors import DataValidator, ValidationError

try:
    DataValidator.validate_stock_data(df, raise_on_error=True)
    print("Data is valid")
except ValidationError as e:
    print(f"Validation failed: {e}")
    # Fix the data or handle error
```

### Handling Cleaning Errors

```python
from src.data.processors import DataCleaner

try:
    df_clean = DataCleaner.clean_stock_data(df)
except ValueError as e:
    print(f"Cleaning failed: {e}")
    # DataFrame might be empty or invalid
```

---

## 🧪 Testing

### Test Coverage

- **81 tests** covering all functionality
- **~90% code coverage**
- All edge cases tested

### Test Files

```
tests/test_data/
├── test_cleaner.py      # DataCleaner tests (36 tests)
└── test_validator.py    # DataValidator tests (45 tests)
```

### Running Tests

```bash
# Run cleaner tests
pytest tests/test_data/test_cleaner.py -v

# Run validator tests
pytest tests/test_data/test_validator.py -v

# Run with coverage
pytest tests/test_data/test_cleaner.py tests/test_data/test_validator.py --cov=src/data/processors
```

---

## 🎯 Best Practices

### 1. Always Validate Before and After Cleaning

```python
# Before
is_valid, errors = DataValidator.validate_stock_data(df, raise_on_error=False)
print(f"Before cleaning: {errors}")

# Clean
df_clean = DataCleaner.clean_stock_data(df)

# After
DataValidator.validate_stock_data(df_clean, raise_on_error=True)
```

### 2. Choose Appropriate Missing Value Strategy

```python
# Time series data: use forward fill
df_clean = DataCleaner.handle_missing_values(df, strategy="ffill")

# Cross-sectional data: use mean
df_clean = DataCleaner.handle_missing_values(df, strategy="mean")

# If data quality is critical: drop
df_clean = DataCleaner.handle_missing_values(df, strategy="drop")
```

### 3. Be Conservative with Outlier Removal

```python
# Conservative (keep more data)
df_clean = DataCleaner.remove_outliers(df, threshold=3.0)

# Aggressive (remove more outliers)
df_clean = DataCleaner.remove_outliers(df, threshold=1.5)

# For stock data, be careful:
# Price spikes might be valid (news, earnings)
```

### 4. Log Data Quality Metrics

```python
from loguru import logger

# Before
initial_rows = len(df)
initial_nulls = df.isnull().sum().sum()

# Clean
df_clean = DataCleaner.clean_stock_data(df)

# After
final_rows = len(df_clean)
final_nulls = df_clean.isnull().sum().sum()

logger.info(f"Rows: {initial_rows} → {final_rows} ({final_rows/initial_rows*100:.1f}%)")
logger.info(f"Nulls: {initial_nulls} → {final_nulls}")
```

---

## 📚 Additional Resources

- [Epic: Data Pipeline](./Epic_DataPipeline.md)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Test Documentation](../tests/README.md)

---

**🧹 Story #2 Complete!**

Data Cleaning & Validation is production-ready and fully tested.
