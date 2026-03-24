# 📦 Epic: Data Pipeline

> Comprehensive data collection, processing, and management system for stock market data

**Epic Status:** ✅ **COMPLETE**
**Version:** 1.0.0
**Last Updated:** 2024-12-21

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Components](#components)
- [Quick Start](#quick-start)
- [Complete Workflow](#complete-workflow)
- [Testing](#testing)
- [Performance](#performance)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

The Data Pipeline Epic provides a complete solution for managing stock market data throughout its lifecycle:

1. **Collection** - Download stock data from Yahoo Finance
2. **Processing** - Clean and validate data
3. **Storage** - Save and load data in multiple formats

### Key Features

✅ Multi-source data collection (Yahoo Finance)
✅ Comprehensive data cleaning (duplicates, missing values, outliers)
✅ Robust data validation (OHLC rules, date ranges, types)
✅ Multi-format support (CSV, Parquet, JSON)
✅ Batch processing capabilities
✅ Error handling and logging
✅ Production-ready with 208 tests

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     DATA PIPELINE                            │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │              │    │              │    │              │  │
│  │  COLLECTION  │───▶│  PROCESSING  │───▶│   STORAGE    │  │
│  │              │    │              │    │              │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│                                                              │
│  • Yahoo Finance     • Cleaning         • CSV/Parquet/JSON │
│  • Batch download    • Validation       • Load/Save        │
│  • Company info      • Transformations  • Batch ops        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

```
Yahoo Finance API
       ↓
YahooFinanceCollector (Story #1)
       ↓
Raw Stock Data (OHLCV)
       ↓
DataCleaner + DataValidator (Story #2)
       ↓
Clean, Validated Data
       ↓
DataLoader (Story #3)
       ↓
Persistent Storage (CSV/Parquet/JSON)
```

---

## 🧩 Components

### Story #1: Data Collection
**Module:** `src/data/collectors`

- **YahooFinanceCollector** - Download stock data from Yahoo Finance
- **BaseCollector** - Abstract base class for collectors

[📖 Full Documentation](./Story_1_YahooFinanceCollector.md)

### Story #2: Data Processing
**Module:** `src/data/processors`

- **DataCleaner** - Clean data (duplicates, missing values, outliers)
- **DataValidator** - Validate data quality and integrity

[📖 Full Documentation](./Story_2_DataCleaningValidation.md)

### Story #3: Data Loading
**Module:** `src/data/loaders`

- **DataLoader** - Load and save data in multiple formats

[📖 Full Documentation](./Story_3_DataLoaders.md)

---

## 🚀 Quick Start

### Installation

```bash
# Install dependencies
pip install pandas numpy yfinance loguru

# Install the package
pip install -e .
```

### Basic Usage

```python
from src.data.collectors import YahooFinanceCollector
from src.data.processors import DataCleaner, DataValidator
from src.data.loaders import DataLoader

# 1. COLLECT DATA
collector = YahooFinanceCollector()
collector.download_and_save(
    symbols=["AAPL", "GOOGL", "MSFT"],
    start_date="2024-01-01",
    end_date="2024-12-31"
)

# 2. LOAD DATA
df = DataLoader.load_stock_data("data/raw/AAPL_2024-01-01_2024-12-31.csv")

# 3. CLEAN DATA
df_clean = DataCleaner.clean_stock_data(
    df,
    remove_dups=True,
    handle_missing=True,
    remove_outliers=True
)

# 4. VALIDATE DATA
is_valid, errors = DataValidator.validate_stock_data(df_clean)

# 5. SAVE PROCESSED DATA
DataLoader.save_dataframe(df_clean, "data/processed/AAPL_clean.parquet")
```

---

## 🔄 Complete Workflow

### Scenario 1: Single Stock Analysis

```python
from src.data.collectors import YahooFinanceCollector
from src.data.processors import DataCleaner, DataValidator
from src.data.loaders import DataLoader
from datetime import datetime, timedelta

# Define date range
end_date = datetime.now()
start_date = end_date - timedelta(days=365)

# Step 1: Download data
collector = YahooFinanceCollector(data_dir="data/raw")
df = collector.download_stock_data(
    symbol="AAPL",
    start_date=start_date,
    end_date=end_date
)

# Step 2: Validate raw data
is_valid, errors = DataValidator.validate_stock_data(
    df,
    raise_on_error=False
)
if not is_valid:
    print(f"Validation errors: {errors}")

# Step 3: Clean data
df_clean = DataCleaner.clean_stock_data(
    df,
    remove_dups=True,
    handle_missing=True,
    missing_strategy="ffill",
    remove_outliers=True,
    outlier_method="iqr"
)

# Step 4: Validate cleaned data
DataValidator.validate_stock_data(df_clean, raise_on_error=True)

# Step 5: Save to multiple formats
DataLoader.save_dataframe(df_clean, "data/processed/AAPL.csv")
DataLoader.save_dataframe(df_clean, "data/processed/AAPL.parquet")

print(f"✅ Processed {len(df_clean)} rows for AAPL")
```

### Scenario 2: Multiple Stocks Portfolio

```python
from src.data.collectors import YahooFinanceCollector
from src.data.processors import DataCleaner, DataValidator
from src.data.loaders import DataLoader

# Define portfolio
symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"]
start_date = "2024-01-01"
end_date = "2024-12-31"

# Step 1: Batch download
collector = YahooFinanceCollector(data_dir="data/raw")
collector.download_and_save(
    symbols=symbols,
    start_date=start_date,
    end_date=end_date
)

# Step 2: Load all files
data_dict = DataLoader.load_multiple_stocks("data/raw", pattern="*.csv")

# Step 3: Process each stock
cleaned_data = {}
for symbol, df in data_dict.items():
    # Clean
    df_clean = DataCleaner.clean_stock_data(df)

    # Validate
    is_valid, errors = DataValidator.validate_stock_data(
        df_clean,
        raise_on_error=False
    )

    if is_valid:
        cleaned_data[symbol] = df_clean
        # Save
        DataLoader.save_dataframe(
            df_clean,
            f"data/processed/{symbol.replace('_data.csv', '')}.parquet"
        )

print(f"✅ Successfully processed {len(cleaned_data)} stocks")

# Step 4: Combine for analysis
combined_df = DataLoader.load_multiple_stocks(
    "data/processed",
    pattern="*.parquet",
    combine=True
)

print(f"Combined dataset: {len(combined_df)} rows, {combined_df['Symbol'].nunique()} symbols")
```

### Scenario 3: Data Quality Pipeline

```python
from src.data.collectors import YahooFinanceCollector
from src.data.processors import DataCleaner, DataValidator
from src.data.loaders import DataLoader
from loguru import logger

def quality_pipeline(symbol: str, start_date: str, end_date: str):
    """Complete data quality pipeline for a stock."""

    logger.info(f"Starting quality pipeline for {symbol}")

    # 1. Download
    collector = YahooFinanceCollector()
    df = collector.download_stock_data(symbol, start_date, end_date)

    if df is None:
        logger.error(f"Failed to download {symbol}")
        return None

    # 2. Initial validation
    is_valid, errors = DataValidator.validate_stock_data(
        df,
        raise_on_error=False
    )

    logger.info(f"Initial validation: {'✅ PASS' if is_valid else '❌ FAIL'}")
    if errors:
        logger.warning(f"Validation errors: {errors}")

    # 3. Data quality metrics (before cleaning)
    initial_nulls = df.isnull().sum().sum()
    initial_duplicates = df.duplicated().sum()

    logger.info(f"Before cleaning: {initial_nulls} nulls, {initial_duplicates} duplicates")

    # 4. Clean
    df_clean = DataCleaner.clean_stock_data(
        df,
        remove_dups=True,
        handle_missing=True,
        missing_strategy="interpolate",
        remove_outliers=True
    )

    # 5. Post-cleaning validation
    DataValidator.validate_stock_data(df_clean, raise_on_error=True)

    # 6. Quality metrics (after cleaning)
    final_nulls = df_clean.isnull().sum().sum()
    final_duplicates = df_clean.duplicated().sum()

    logger.info(f"After cleaning: {final_nulls} nulls, {final_duplicates} duplicates")
    logger.info(f"Rows: {len(df)} → {len(df_clean)} ({len(df_clean)/len(df)*100:.1f}% retained)")

    # 7. Save
    DataLoader.save_dataframe(df_clean, f"data/quality/{symbol}_clean.parquet")

    logger.info(f"✅ Quality pipeline complete for {symbol}")
    return df_clean

# Run pipeline
df = quality_pipeline("AAPL", "2024-01-01", "2024-12-31")
```

---

## 🧪 Testing

### Test Coverage

| Component | Tests | Coverage | Status |
|-----------|-------|----------|--------|
| Data Collectors | 72 | ~85% | ✅ |
| Data Processors | 81 | ~90% | ✅ |
| Data Loaders | 55 | ~92% | ✅ |
| **Total** | **208** | **~89%** | ✅ |

### Running Tests

```bash
# Run all Data Pipeline tests
pytest tests/test_data/ -v

# Run with coverage
pytest tests/test_data/ --cov=src/data --cov-report=html

# Run specific component tests
pytest tests/test_data/test_yahoo_finance_collector.py -v
pytest tests/test_data/test_cleaner.py -v
pytest tests/test_data/test_data_loader.py -v
```

### Test Organization

```
tests/test_data/
├── conftest.py                         # Shared fixtures
├── test_base_collector.py              # Base class tests
├── test_yahoo_finance_collector.py     # Collector unit tests
├── test_yahoo_finance_edge_cases.py    # Edge cases
├── test_integration.py                 # Collection integration tests
├── test_cleaner.py                     # Cleaning tests
├── test_validator.py                   # Validation tests
└── test_data_loader.py                 # Loader tests
```

---

## ⚡ Performance

### Benchmarks

**Data Collection:**
- Single stock (1 year): ~2-3 seconds
- Multiple stocks (5 stocks, 1 year): ~10-15 seconds
- Batch download with retry: Handles API rate limits

**Data Processing:**
- Cleaning (10,000 rows): <1 second
- Validation (10,000 rows): <0.5 seconds
- Outlier detection (IQR): <1 second

**Data Loading:**
- CSV load (10,000 rows): ~0.5 seconds
- Parquet load (10,000 rows): ~0.1 seconds
- Parquet save (10,000 rows): ~0.2 seconds

### Optimization Tips

```python
# 1. Use Parquet for large datasets (faster than CSV)
DataLoader.save_dataframe(df, "data.parquet")  # Faster
# vs
DataLoader.save_dataframe(df, "data.csv")  # Slower

# 2. Load only needed columns
df = DataLoader.load_stock_data(
    "data.csv",
    usecols=["Date", "Close", "Volume"]  # Only load these
)

# 3. Batch process with combine=True
df = DataLoader.load_multiple_stocks(
    "data/",
    combine=True  # Single DataFrame, faster
)

# 4. Use appropriate cleaning strategies
# Fast: drop, zero
# Medium: ffill, bfill
# Slow: interpolate, mean

# 5. Skip validation for trusted data
df = DataLoader.load_stock_data("data.csv", validate=False)
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. Import Errors

**Problem:**
```python
ModuleNotFoundError: No module named 'src'
```

**Solution:**
```bash
# Add src to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Or install in development mode
pip install -e .
```

#### 2. Yahoo Finance API Errors

**Problem:**
```
Failed to download data for AAPL
```

**Solution:**
```python
# Check internet connection
# Verify symbol is valid
# Add retry logic
import time

for attempt in range(3):
    try:
        df = collector.download_stock_data("AAPL", start, end)
        break
    except Exception as e:
        if attempt < 2:
            time.sleep(2)
        else:
            raise
```

#### 3. Validation Errors

**Problem:**
```
ValidationError: 5 rows where High < Low
```

**Solution:**
```python
# Option 1: Fix data
df_clean = DataCleaner.clean_stock_data(df, remove_outliers=True)

# Option 2: Skip validation
is_valid, errors = DataValidator.validate_stock_data(
    df,
    check_ohlc_relationship=False,  # Skip OHLC checks
    raise_on_error=False
)
```

#### 4. Memory Issues with Large Datasets

**Problem:**
```
MemoryError: Unable to allocate array
```

**Solution:**
```python
# Load in chunks
for filepath in DataLoader.list_data_files("data/"):
    df = DataLoader.load_stock_data(filepath, nrows=10000)
    process_chunk(df)

# Use Parquet (more memory efficient)
DataLoader.save_dataframe(df, "data.parquet")
```

#### 5. File Not Found Errors

**Problem:**
```
DataLoadError: File not found: data/AAPL.csv
```

**Solution:**
```python
from pathlib import Path

# Check if file exists
filepath = Path("data/AAPL.csv")
if not filepath.exists():
    print(f"File not found: {filepath}")
    # Download it
    collector.download_and_save("AAPL", start, end, filename=filepath.name)

# List available files
files = DataLoader.list_data_files("data/", detailed=True)
for info in files:
    print(f"{info['name']}: {info['size_mb']:.2f} MB")
```

---

## 📚 Additional Resources

### Documentation

- [Story #1: Yahoo Finance Collector](./Story_1_YahooFinanceCollector.md)
- [Story #2: Data Cleaning & Validation](./Story_2_DataCleaningValidation.md)
- [Story #3: Data Loaders](./Story_3_DataLoaders.md)
- [Test Guide](../tests/README.md)

### API Reference

See individual story documentation for detailed API reference.

### Examples

See `examples/` directory for complete working examples.

---

## 🎯 Best Practices

### 1. Always Validate Data

```python
# Before processing
DataValidator.validate_stock_data(df, raise_on_error=True)

# After processing
DataValidator.validate_stock_data(df_clean, raise_on_error=True)
```

### 2. Use Appropriate File Formats

```python
# Development: CSV (human-readable)
DataLoader.save_dataframe(df, "debug.csv")

# Production: Parquet (efficient)
DataLoader.save_dataframe(df, "production.parquet")
```

### 3. Handle Errors Gracefully

```python
try:
    df = DataLoader.load_stock_data("data.csv")
except DataLoadError as e:
    logger.error(f"Failed to load: {e}")
    # Fallback or retry
```

### 4. Log Important Operations

```python
from loguru import logger

logger.info(f"Processing {len(symbols)} symbols")
logger.debug(f"Data shape: {df.shape}")
logger.warning(f"Found {nulls} missing values")
```

### 5. Use Type Hints

```python
from typing import List
import pandas as pd

def process_stocks(symbols: List[str]) -> pd.DataFrame:
    """Process multiple stocks."""
    # Your code here
```

---

## 📝 Version History

### v1.0.0 (2024-12-21)
- ✅ Initial release
- ✅ Yahoo Finance collector
- ✅ Data cleaning and validation
- ✅ Multi-format data loaders
- ✅ 208 tests with ~89% coverage

---

## 👥 Contributors

- **ML/Backend Engineer** - Implementation
- **Alex Chen (Lead QA Engineer)** - Testing & Quality Assurance

---

## 📄 License

See LICENSE file for details.

---

**🎉 Data Pipeline Epic Complete!**

All components are production-ready and fully tested.
