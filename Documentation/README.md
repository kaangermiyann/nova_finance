# 📚 Nova Finance Documentation

> Comprehensive documentation for the Nova Finance ML Service

**Last Updated:** 2024-12-21
**Version:** 1.0.0

---

## 📁 Documentation Structure

```
Documentation/
├── README.md                              # This file
├── Epic_DataPipeline.md                   # Data Pipeline Epic Overview
├── Story_1_YahooFinanceCollector.md       # Yahoo Finance Data Collection
├── Story_2_DataCleaningValidation.md      # Data Cleaning & Validation
└── Story_3_DataLoaders.md                 # Data Loading & Saving
```

---

## 🎯 Quick Navigation

### Epic Documentation

**[📦 Epic: Data Pipeline](./Epic_DataPipeline.md)**
- Complete overview of the data pipeline
- Architecture and data flow
- End-to-end workflow examples
- Performance benchmarks
- Troubleshooting guide

### Story Documentation

**[📊 Story #1: Yahoo Finance Collector](./Story_1_YahooFinanceCollector.md)**
- Download stock data from Yahoo Finance
- Single and batch downloads
- Company metadata retrieval
- 72 tests | ~85% coverage

**[🧹 Story #2: Data Cleaning & Validation](./Story_2_DataCleaningValidation.md)**
- Clean data (duplicates, missing values, outliers)
- Validate data quality and integrity
- Complete cleaning pipeline
- 81 tests | ~90% coverage

**[💾 Story #3: Data Loaders](./Story_3_DataLoaders.md)**
- Load and save data in multiple formats (CSV, Parquet, JSON)
- Batch processing capabilities
- File utilities
- 55 tests | ~92% coverage

---

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone <repository-url>
cd nova_finance

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Basic Usage

```python
from src.data.collectors import YahooFinanceCollector
from src.data.processors import DataCleaner, DataValidator
from src.data.loaders import DataLoader

# 1. COLLECT: Download stock data
collector = YahooFinanceCollector()
collector.download_and_save("AAPL", "2024-01-01", "2024-12-31")

# 2. LOAD: Load the data
df = DataLoader.load_stock_data("data/raw/AAPL_2024-01-01_2024-12-31.csv")

# 3. CLEAN: Clean the data
df_clean = DataCleaner.clean_stock_data(df)

# 4. VALIDATE: Ensure data quality
DataValidator.validate_stock_data(df_clean, raise_on_error=True)

# 5. SAVE: Save processed data
DataLoader.save_dataframe(df_clean, "data/processed/AAPL_clean.parquet")
```

---

## 📖 Documentation Guide

### For Beginners

Start here:
1. [Epic Overview](./Epic_DataPipeline.md) - Understand the overall architecture
2. [Quick Start](#quick-start) - Get running quickly
3. [Story #1](./Story_1_YahooFinanceCollector.md) - Learn data collection
4. [Story #2](./Story_2_DataCleaningValidation.md) - Learn data processing
5. [Story #3](./Story_3_DataLoaders.md) - Learn data persistence

### For Developers

**API Reference:**
- Each story documentation contains complete API reference
- Method signatures with type hints
- Parameter descriptions
- Return value specifications
- Exception handling

**Code Examples:**
- Basic usage examples in each section
- Advanced usage patterns
- Real-world scenarios
- Best practices

**Testing:**
- Test coverage information
- Running tests
- Writing new tests

### For System Architects

**Architecture:**
- [Epic Documentation](./Epic_DataPipeline.md#architecture)
- Data flow diagrams
- Component interactions
- Performance characteristics

**Best Practices:**
- Design patterns used
- Error handling strategies
- Performance optimization
- Scalability considerations

---

## 🏗️ Component Overview

### Data Pipeline Epic

The Data Pipeline Epic provides a complete solution for stock market data management:

```
┌─────────────────────────────────────────────────────────────┐
│                     DATA PIPELINE                            │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  COLLECTION  ──▶  PROCESSING  ──▶  STORAGE                  │
│                                                              │
│  • Yahoo Finance   • Cleaning        • CSV/Parquet/JSON    │
│  • Batch ops       • Validation      • Load/Save           │
│  • Metadata        • Transforms      • Batch ops           │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

**Statistics:**
- **3 Stories** (Issues #1, #2, #3)
- **208 Tests** total
- **~89% Coverage** average
- **Production Ready** ✅

---

## 📊 Features by Story

### Story #1: Data Collection
```python
from src.data.collectors import YahooFinanceCollector

collector = YahooFinanceCollector()

# Single stock
df = collector.download_stock_data("AAPL", "2024-01-01", "2024-12-31")

# Multiple stocks
collector.download_and_save(
    ["AAPL", "GOOGL", "MSFT"],
    "2024-01-01",
    "2024-12-31"
)

# Company info
info = collector.get_stock_info("AAPL")
```

**Features:**
- Yahoo Finance integration
- Batch downloads
- Auto-save to CSV
- Company metadata
- Error handling

---

### Story #2: Data Processing
```python
from src.data.processors import DataCleaner, DataValidator

# Clean data
df_clean = DataCleaner.clean_stock_data(
    df,
    remove_dups=True,
    handle_missing=True,
    remove_outliers=True
)

# Validate data
is_valid, errors = DataValidator.validate_stock_data(df_clean)
```

**Features:**
- Remove duplicates
- Handle missing values (6 strategies)
- Remove outliers (IQR, Z-score)
- OHLC validation
- Date range validation
- Type validation

---

### Story #3: Data Storage
```python
from src.data.loaders import DataLoader

# Load single file
df = DataLoader.load_stock_data("data/AAPL.csv")

# Load multiple files
data_dict = DataLoader.load_multiple_stocks("data/stocks/")

# Save to different formats
DataLoader.save_dataframe(df, "output/data.csv")
DataLoader.save_dataframe(df, "output/data.parquet")
DataLoader.save_dataframe(df, "output/data.json")
```

**Features:**
- Multi-format support (CSV, Parquet, JSON)
- Batch loading
- Combine option
- File utilities
- Auto-directory creation

---

## 🧪 Testing

### Overall Test Coverage

| Component | Tests | Coverage | Status |
|-----------|-------|----------|--------|
| Data Collectors | 72 | ~85% | ✅ |
| Data Processors | 81 | ~90% | ✅ |
| Data Loaders | 55 | ~92% | ✅ |
| **Total** | **208** | **~89%** | ✅ |

### Running Tests

```bash
# Run all tests
pytest tests/test_data/ -v

# Run with coverage
pytest tests/test_data/ --cov=src/data --cov-report=html

# Run specific story tests
pytest tests/test_data/test_*collector.py -v      # Story #1
pytest tests/test_data/test_cleaner.py -v         # Story #2
pytest tests/test_data/test_validator.py -v       # Story #2
pytest tests/test_data/test_data_loader.py -v     # Story #3

# View coverage report
open htmlcov/index.html
```

---

## 🎯 Use Cases

### Use Case 1: Daily Data Collection

```python
# Collect daily data for portfolio
collector = YahooFinanceCollector(data_dir="data/daily")
portfolio = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"]

collector.download_and_save(
    portfolio,
    start_date=datetime.now() - timedelta(days=1),
    end_date=datetime.now()
)
```

### Use Case 2: Historical Backfill

```python
# Backfill 5 years of data
for year in range(2019, 2024):
    collector.download_and_save(
        "AAPL",
        f"{year}-01-01",
        f"{year}-12-31",
        filename=f"AAPL_{year}.csv"
    )
```

### Use Case 3: Data Quality Pipeline

```python
# Load → Clean → Validate → Save
df = DataLoader.load_stock_data("data/raw/AAPL.csv")
df_clean = DataCleaner.clean_stock_data(df)
DataValidator.validate_stock_data(df_clean, raise_on_error=True)
DataLoader.save_dataframe(df_clean, "data/processed/AAPL.parquet")
```

### Use Case 4: Batch Processing

```python
# Process entire directory
raw_files = DataLoader.load_multiple_stocks("data/raw/")

for filename, df in raw_files.items():
    df_clean = DataCleaner.clean_stock_data(df)
    symbol = filename.replace(".csv", "")
    DataLoader.save_dataframe(df_clean, f"data/processed/{symbol}.parquet")
```

---

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**
   - Solution: Ensure `src` is in PYTHONPATH or install with `pip install -e .`

2. **Yahoo Finance API Issues**
   - Solution: Check internet connection, verify symbol, add retry logic

3. **Validation Errors**
   - Solution: Use cleaning pipeline or adjust validation parameters

4. **File Not Found**
   - Solution: Check file paths, use `list_data_files()` to see available files

5. **Memory Issues**
   - Solution: Use Parquet format, load in chunks, or process files individually

See individual story documentation for detailed troubleshooting.

---

## 📚 Additional Resources

### Internal Documentation
- [Test Guide](../tests/README.md)
- [QA Reports](../QA_REPORT_*.md)
- [Test Execution Guide](../RUN_TESTS.md)

### External Resources
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [yfinance Package](https://github.com/ranaroussi/yfinance)
- [Apache Parquet](https://parquet.apache.org/)
- [Loguru Logging](https://github.com/Delgan/loguru)

### Project Information
- GitHub: [Nova Finance Repository](https://github.com/kaangermiyann/nova_finance)
- Issues: [GitHub Issues](https://github.com/kaangermiyann/nova_finance/issues)

---

## 🤝 Contributing

### Documentation Updates

If you find issues or want to improve documentation:

1. Edit the relevant markdown file in `Documentation/`
2. Follow the existing format and structure
3. Include code examples where helpful
4. Submit a pull request

### Adding New Features

When adding new features:

1. Implement the feature
2. Write tests (aim for >80% coverage)
3. Document the API in the appropriate story file
4. Add usage examples
5. Update the Epic documentation if needed

---

## 📞 Support

### Getting Help

- **Documentation Issues**: Check this documentation first
- **Bug Reports**: [GitHub Issues](https://github.com/kaangermiyann/nova_finance/issues)
- **Questions**: Check existing issues or create a new one
- **Feature Requests**: Create a GitHub issue with `enhancement` label

### Team Contacts

- **ML/Backend Engineer**: Implementation
- **Lead QA Engineer (Alex Chen)**: Testing & Quality

---

## 📄 License

See [LICENSE](../LICENSE) file for details.

---

## 🎉 Status

**Data Pipeline Epic: COMPLETE ✅**

All components are production-ready, fully tested, and documented.

---

**Happy Coding! 🚀**
