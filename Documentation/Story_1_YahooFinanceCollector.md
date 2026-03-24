# 📊 Story #1: Yahoo Finance Data Collector

> Download historical stock market data from Yahoo Finance

**Status:** ✅ **COMPLETE**
**Module:** `src.data.collectors`
**Tests:** 72 tests | Coverage: ~85%

---

## 📋 Table of Contents

- [Overview](#overview)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Reference](#api-reference)
- [Usage Examples](#usage-examples)
- [Error Handling](#error-handling)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

The Yahoo Finance Collector provides a robust interface for downloading stock market data from Yahoo Finance. It supports:

- ✅ Single stock downloads
- ✅ Multiple stock batch downloads
- ✅ Automatic CSV file saving
- ✅ Company metadata retrieval
- ✅ Comprehensive error handling
- ✅ Detailed logging

### Components

1. **BaseCollector** - Abstract base class for all collectors
2. **YahooFinanceCollector** - Yahoo Finance implementation

---

## 📦 Installation

```bash
# Install required packages
pip install yfinance pandas loguru

# Or install from requirements
pip install -r requirements.txt
```

---

## 🚀 Quick Start

### Basic Usage

```python
from src.data.collectors import YahooFinanceCollector

# Initialize collector
collector = YahooFinanceCollector(data_dir="data/raw")

# Download single stock
df = collector.download_stock_data(
    symbol="AAPL",
    start_date="2024-01-01",
    end_date="2024-12-31"
)

print(f"Downloaded {len(df)} rows for AAPL")
```

### Save to File

```python
# Download and save automatically
collector.download_and_save(
    symbols="AAPL",
    start_date="2024-01-01",
    end_date="2024-12-31"
)
# Saves to: data/raw/AAPL_2024-01-01_2024-12-31.csv
```

### Multiple Stocks

```python
# Download multiple stocks
symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"]

collector.download_and_save(
    symbols=symbols,
    start_date="2024-01-01",
    end_date="2024-12-31"
)
# Saves to: data/raw/multiple_stocks_2024-01-01_2024-12-31.csv
```

---

## 📖 API Reference

### BaseCollector

Abstract base class for all data collectors.

#### Constructor

```python
BaseCollector(data_dir: Optional[Path] = None)
```

**Parameters:**
- `data_dir` (Path, optional): Directory to save data. Default: `data/raw`

#### Methods

##### `_validate_dataframe(df, required_columns)`

Validate DataFrame contains required columns.

**Parameters:**
- `df` (pd.DataFrame): DataFrame to validate
- `required_columns` (list): List of required column names

**Returns:**
- `bool`: True if valid, False otherwise

---

### YahooFinanceCollector

Download stock data from Yahoo Finance.

#### Constructor

```python
YahooFinanceCollector(data_dir: Optional[Path] = None)
```

**Parameters:**
- `data_dir` (Path, optional): Directory to save collected data

**Example:**
```python
# Default directory (data/raw)
collector = YahooFinanceCollector()

# Custom directory
collector = YahooFinanceCollector(data_dir="my_data/stocks")
```

---

#### Methods

##### `download_stock_data(symbol, start_date, end_date)`

Download historical stock data for a single symbol.

**Parameters:**
- `symbol` (str): Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
- `start_date` (str | datetime): Start date (YYYY-MM-DD or datetime)
- `end_date` (str | datetime): End date (YYYY-MM-DD or datetime)

**Returns:**
- `pd.DataFrame | None`: OHLCV data with Symbol column, or None if failed

**Raises:**
- No exceptions raised; returns None on error

**Example:**
```python
# String dates
df = collector.download_stock_data("AAPL", "2024-01-01", "2024-12-31")

# Datetime objects
from datetime import datetime
start = datetime(2024, 1, 1)
end = datetime(2024, 12, 31)
df = collector.download_stock_data("AAPL", start, end)

# Check result
if df is not None:
    print(f"Downloaded {len(df)} rows")
    print(df.head())
else:
    print("Download failed")
```

**DataFrame Schema:**
```
Columns: [Open, High, Low, Close, Volume, Symbol]
Index: DatetimeIndex
```

---

##### `download_multiple_stocks(symbols, start_date, end_date)`

Download data for multiple stocks.

**Parameters:**
- `symbols` (List[str]): List of stock ticker symbols
- `start_date` (str | datetime): Start date
- `end_date` (str | datetime): End date

**Returns:**
- `Dict[str, pd.DataFrame]`: Dictionary mapping symbols to DataFrames

**Example:**
```python
symbols = ["AAPL", "GOOGL", "MSFT"]
data_dict = collector.download_multiple_stocks(
    symbols,
    "2024-01-01",
    "2024-12-31"
)

# Access individual DataFrames
for symbol, df in data_dict.items():
    print(f"{symbol}: {len(df)} rows")
```

**Partial Failure Handling:**
If some downloads fail, returns successful ones without raising errors.

```python
symbols = ["AAPL", "INVALID_SYMBOL", "GOOGL"]
results = collector.download_multiple_stocks(symbols, "2024-01-01", "2024-12-31")
# Returns: {"AAPL": df1, "GOOGL": df2}
# "INVALID_SYMBOL" is skipped with warning
```

---

##### `download_and_save(symbols, start_date, end_date, filename=None)`

Download data and save to CSV.

**Parameters:**
- `symbols` (str | List[str]): Single symbol or list of symbols
- `start_date` (str | datetime): Start date
- `end_date` (str | datetime): End date
- `filename` (str, optional): Custom filename. Auto-generated if None.

**Raises:**
- `ValueError`: If no data was downloaded

**Example:**
```python
# Single stock with auto-generated filename
collector.download_and_save("AAPL", "2024-01-01", "2024-12-31")
# Saves to: data/raw/AAPL_2024-01-01_2024-12-31.csv

# Multiple stocks with custom filename
collector.download_and_save(
    ["AAPL", "GOOGL"],
    "2024-01-01",
    "2024-12-31",
    filename="tech_stocks.csv"
)
# Saves to: data/raw/tech_stocks.csv
```

**File Format:**
```csv
Date,Open,High,Low,Close,Volume,Symbol
2024-01-01,100.0,105.0,95.0,102.0,1000000,AAPL
...
```

---

##### `get_stock_info(symbol)`

Get company metadata for a stock.

**Parameters:**
- `symbol` (str): Stock ticker symbol

**Returns:**
- `Dict | None`: Company information dictionary, or None if failed

**Example:**
```python
info = collector.get_stock_info("AAPL")

if info:
    print(f"Name: {info['longName']}")
    print(f"Sector: {info['sector']}")
    print(f"Industry: {info['industry']}")
    print(f"Market Cap: ${info['marketCap']:,}")
```

**Available Fields:**
```python
{
    'symbol': 'AAPL',
    'longName': 'Apple Inc.',
    'shortName': 'Apple',
    'sector': 'Technology',
    'industry': 'Consumer Electronics',
    'marketCap': 3000000000000,
    'currency': 'USD',
    'exchange': 'NASDAQ',
    'country': 'United States',
    # ... and many more
}
```

---

## 💡 Usage Examples

### Example 1: Daily Data Collection Script

```python
#!/usr/bin/env python3
"""Daily stock data collection script."""

from src.data.collectors import YahooFinanceCollector
from datetime import datetime, timedelta
from loguru import logger

def collect_daily_data():
    """Collect latest stock data."""

    # Define stocks to track
    portfolio = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"]

    # Define date range (last 30 days)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)

    # Initialize collector
    collector = YahooFinanceCollector(data_dir="data/daily")

    # Download data
    logger.info(f"Collecting data for {len(portfolio)} stocks")

    try:
        collector.download_and_save(
            symbols=portfolio,
            start_date=start_date,
            end_date=end_date,
            filename=f"portfolio_{end_date.strftime('%Y%m%d')}.csv"
        )
        logger.info("✅ Daily collection complete")
    except ValueError as e:
        logger.error(f"❌ Collection failed: {e}")

if __name__ == "__main__":
    collect_daily_data()
```

---

### Example 2: Historical Data Backfill

```python
from src.data.collectors import YahooFinanceCollector
from datetime import datetime, timedelta
import time

def backfill_historical_data(symbol: str, years: int = 5):
    """Backfill historical data for a stock."""

    collector = YahooFinanceCollector(data_dir=f"data/historical/{symbol}")

    end_date = datetime.now()

    # Download year by year to avoid API limits
    for year in range(years):
        year_end = end_date - timedelta(days=365 * year)
        year_start = year_end - timedelta(days=365)

        print(f"Downloading {symbol} for {year_start.year}...")

        collector.download_and_save(
            symbol,
            year_start,
            year_end,
            filename=f"{symbol}_{year_start.year}.csv"
        )

        time.sleep(1)  # Rate limiting

    print(f"✅ Backfill complete for {symbol}")

# Backfill 5 years for AAPL
backfill_historical_data("AAPL", years=5)
```

---

### Example 3: Sector Analysis Data Collection

```python
from src.data.collectors import YahooFinanceCollector

# Define sectors
sectors = {
    "Tech": ["AAPL", "GOOGL", "MSFT", "NVDA"],
    "Finance": ["JPM", "BAC", "GS", "MS"],
    "Healthcare": ["JNJ", "PFE", "UNH", "ABBV"],
}

collector = YahooFinanceCollector()

# Collect by sector
for sector, symbols in sectors.items():
    print(f"Collecting {sector} sector...")

    data_dict = collector.download_multiple_stocks(
        symbols,
        "2024-01-01",
        "2024-12-31"
    )

    # Save each stock separately
    for symbol, df in data_dict.items():
        filename = f"sectors/{sector}/{symbol}.csv"
        collector.save_dataframe(df, filename)

    print(f"✅ {sector}: {len(data_dict)}/{len(symbols)} stocks collected")
```

---

### Example 4: Stock Screener with Metadata

```python
from src.data.collectors import YahooFinanceCollector
import pandas as pd

def screen_stocks(symbols: list, min_market_cap: float = 1e9):
    """Screen stocks by market cap."""

    collector = YahooFinanceCollector()
    screened = []

    for symbol in symbols:
        info = collector.get_stock_info(symbol)

        if info and info.get('marketCap', 0) >= min_market_cap:
            screened.append({
                'Symbol': symbol,
                'Name': info.get('longName'),
                'Sector': info.get('sector'),
                'Market Cap': info.get('marketCap'),
            })

    return pd.DataFrame(screened)

# Screen tech stocks
tech_stocks = ["AAPL", "GOOGL", "MSFT", "NVDA", "AMD", "INTC"]
results = screen_stocks(tech_stocks, min_market_cap=100e9)

print(results)
```

---

## ⚠️ Error Handling

### Common Errors

#### Invalid Symbol

```python
df = collector.download_stock_data("INVALID_SYMBOL", "2024-01-01", "2024-12-31")
# Returns: None
# Logs: WARNING - No data found for symbol: INVALID_SYMBOL
```

#### No Data for Date Range

```python
# Future dates
df = collector.download_stock_data("AAPL", "2025-01-01", "2025-12-31")
# Returns: None
```

#### API Errors

```python
# Network issues, API rate limits, etc.
df = collector.download_stock_data("AAPL", "2024-01-01", "2024-12-31")
# Returns: None
# Logs: ERROR - Error downloading data for AAPL: <error message>
```

### Error Handling Best Practices

```python
from loguru import logger

def safe_download(symbol, start, end, max_retries=3):
    """Download with retry logic."""

    collector = YahooFinanceCollector()

    for attempt in range(max_retries):
        df = collector.download_stock_data(symbol, start, end)

        if df is not None:
            logger.info(f"✅ Downloaded {symbol}")
            return df

        if attempt < max_retries - 1:
            logger.warning(f"Retry {attempt + 1}/{max_retries} for {symbol}")
            time.sleep(2)

    logger.error(f"❌ Failed to download {symbol} after {max_retries} attempts")
    return None

# Usage
df = safe_download("AAPL", "2024-01-01", "2024-12-31")
```

---

## 🧪 Testing

### Test Coverage

- **72 tests** covering all functionality
- **~85% code coverage**
- All edge cases tested

### Test Files

```
tests/test_data/
├── test_base_collector.py              # Base class tests (15 tests)
├── test_yahoo_finance_collector.py     # Core functionality (16 tests)
├── test_yahoo_finance_edge_cases.py    # Edge cases (28 tests)
└── test_integration.py                 # Integration tests (13 tests)
```

### Running Tests

```bash
# Run all collector tests
pytest tests/test_data/test_*collector.py -v

# Run with coverage
pytest tests/test_data/test_*collector.py --cov=src/data/collectors

# Run specific test
pytest tests/test_data/test_yahoo_finance_collector.py::TestYahooFinanceCollector::test_download_stock_data_success -v
```

### Test Examples

```python
# Example test from test suite
def test_download_stock_data_success(mock_ticker, collector, sample_stock_data):
    """Test successful download of stock data."""
    # Setup mock
    mock_ticker_instance = Mock()
    mock_ticker_instance.history.return_value = sample_stock_data
    mock_ticker.return_value = mock_ticker_instance

    # Download data
    result = collector.download_stock_data("AAPL", "2024-01-01", "2024-01-10")

    # Assertions
    assert result is not None
    assert len(result) == len(sample_stock_data)
    assert "Symbol" in result.columns
```

---

## 🐛 Troubleshooting

### Problem: Import Error

```
ModuleNotFoundError: No module named 'yfinance'
```

**Solution:**
```bash
pip install yfinance
```

---

### Problem: No Data Downloaded

```
WARNING - No data found for symbol: AAPL
```

**Solutions:**
1. Check internet connection
2. Verify symbol is valid
3. Check date range (not in future)
4. Try different date range

```python
# Debug
info = collector.get_stock_info("AAPL")
if info:
    print("Symbol is valid")
else:
    print("Invalid symbol")
```

---

### Problem: API Rate Limiting

**Solution:**
```python
import time

symbols = ["AAPL", "GOOGL", "MSFT", ...]

for symbol in symbols:
    collector.download_and_save(symbol, start, end)
    time.sleep(1)  # Add delay
```

---

### Problem: Missing Columns

```
ERROR - Downloaded data for AAPL is missing required columns
```

**Solution:**
This indicates a fundamental issue with the data source. Check:
1. Yahoo Finance API status
2. Symbol validity
3. Date range

---

## 📚 Additional Resources

- [Yahoo Finance Documentation](https://finance.yahoo.com/)
- [yfinance Package](https://github.com/ranaroussi/yfinance)
- [Epic: Data Pipeline](./Epic_DataPipeline.md)
- [Test Documentation](../tests/README.md)

---

## 🎯 Best Practices

1. **Always check return values**
   ```python
   df = collector.download_stock_data(symbol, start, end)
   if df is None:
       # Handle error
   ```

2. **Use appropriate date ranges**
   ```python
   # Good: Historical data
   df = collector.download_stock_data("AAPL", "2020-01-01", "2024-12-31")

   # Bad: Future dates
   df = collector.download_stock_data("AAPL", "2025-01-01", "2025-12-31")
   ```

3. **Save data for reuse**
   ```python
   # Download once, save for later use
   collector.download_and_save(symbols, start, end)
   ```

4. **Handle batch failures gracefully**
   ```python
   data_dict = collector.download_multiple_stocks(symbols, start, end)
   successful = len(data_dict)
   failed = len(symbols) - successful
   print(f"Success: {successful}, Failed: {failed}")
   ```

---

**📊 Story #1 Complete!**

Yahoo Finance Collector is production-ready and fully tested.
