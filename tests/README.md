# 🧪 Test Suite Documentation

## Overview

Comprehensive test suite for Nova Finance ML Service, ensuring quality and reliability across all components.

**Lead QA Engineer:** Alex Chen
**Coverage Target:** >70% (Ideal: >80%)
**Framework:** pytest + pytest-cov

---

## 📁 Test Structure

```
tests/
├── conftest.py                              # Shared fixtures & configuration
├── test_data/                               # Data pipeline tests
│   ├── test_base_collector.py              # BaseCollector abstract class tests
│   ├── test_yahoo_finance_collector.py     # YahooFinanceCollector unit tests
│   ├── test_yahoo_finance_edge_cases.py    # Edge cases & boundary tests
│   └── test_integration.py                  # Integration tests for data flow
├── test_features/                           # Feature engineering tests (TBD)
├── test_models/                             # ML model tests (TBD)
└── test_api/                                # API endpoint tests (TBD)
```

---

## 🚀 Running Tests

### Quick Start

```bash
# Activate virtual environment
source venv/bin/activate  # or: venv\Scripts\activate on Windows

# Install test dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html --cov-report=term

# View coverage report
open htmlcov/index.html
```

### Test Categories

```bash
# Run only unit tests (fast)
pytest -m unit

# Run only integration tests
pytest -m integration

# Run specific module tests
pytest tests/test_data/

# Run specific test file
pytest tests/test_data/test_yahoo_finance_collector.py

# Run specific test
pytest tests/test_data/test_yahoo_finance_collector.py::TestYahooFinanceCollector::test_download_stock_data_success

# Skip slow tests
pytest -m "not slow"
```

### Verbose Output

```bash
# Verbose output with test names
pytest -v

# Show print statements
pytest -s

# Show local variables on failure
pytest -l

# Stop on first failure
pytest -x

# Run last failed tests
pytest --lf
```

---

## 📊 Current Test Coverage

### Data Pipeline (Issue #1 - COMPLETED ✅)

**Files Tested:**
- `src/data/collectors/base.py` ✅
- `src/data/collectors/yahoo_finance.py` ✅

**Test Files:**
1. **test_base_collector.py** (15 tests)
   - Initialization tests
   - Abstract method validation
   - DataFrame validation logic
   - Path handling

2. **test_yahoo_finance_collector.py** (16 tests)
   - Download single/multiple stocks
   - Save to CSV functionality
   - Stock info retrieval
   - Error handling
   - Mock-based unit tests

3. **test_yahoo_finance_edge_cases.py** (28 tests)
   - Empty/invalid symbols
   - Date validation (past, future, invalid ranges)
   - Large symbol lists
   - File operations edge cases
   - NaN/duplicate data handling
   - Filename special characters
   - Boundary conditions

4. **test_integration.py** (13 tests)
   - End-to-end workflows
   - File I/O integration
   - Data validation integration
   - Multiple collector coordination
   - Error recovery

**Total Tests:** 72 tests
**Estimated Coverage:** ~85%

---

## 🧩 Shared Fixtures (conftest.py)

### Available Fixtures

```python
@pytest.fixture
def sample_stock_data():
    """Standard OHLCV data for testing"""

@pytest.fixture
def sample_stock_data_with_nulls():
    """Data with NaN values"""

@pytest.fixture
def incomplete_stock_data():
    """Data missing required columns"""

@pytest.fixture
def date_range():
    """Common date ranges (string & datetime)"""

@pytest.fixture
def temp_data_dir(tmp_path):
    """Temporary directory for file tests"""

@pytest.fixture
def stock_symbols():
    """Valid/invalid stock symbols"""

@pytest.fixture
def sample_company_info():
    """Company metadata response"""
```

### Usage Example

```python
def test_example(sample_stock_data, temp_data_dir):
    """Use shared fixtures in your tests."""
    collector = YahooFinanceCollector(data_dir=temp_data_dir)
    # ... test code
```

---

## ✅ Test Quality Standards

### Required for All Tests

1. **Descriptive Names:** `test_download_stock_data_with_empty_symbol`
2. **Docstrings:** Explain what the test verifies
3. **AAA Pattern:** Arrange, Act, Assert
4. **Independence:** Tests must not depend on each other
5. **Deterministic:** Same input → same output
6. **Fast:** Unit tests < 100ms (use mocks for I/O)

### Example Test Structure

```python
def test_download_stock_data_success(mock_ticker, collector, sample_stock_data):
    """Test successful download of stock data."""
    # Arrange
    mock_ticker_instance = Mock()
    mock_ticker_instance.history.return_value = sample_stock_data
    mock_ticker.return_value = mock_ticker_instance

    # Act
    result = collector.download_stock_data("AAPL", "2024-01-01", "2024-01-10")

    # Assert
    assert result is not None
    assert len(result) == len(sample_stock_data)
    assert "Symbol" in result.columns
```

---

## 🎯 Testing Strategies

### Unit Tests

- **Purpose:** Test individual functions/methods in isolation
- **Speed:** Very fast (<100ms per test)
- **Dependencies:** Use mocks for external services
- **Coverage:** >80% of code paths

### Integration Tests

- **Purpose:** Test component interactions
- **Speed:** Moderate (may involve file I/O)
- **Dependencies:** Real file system, mocked APIs
- **Coverage:** Critical workflows

### Edge Cases

- **Purpose:** Test boundary conditions and unusual inputs
- **Examples:**
  - Empty strings, null values
  - Very large/small inputs
  - Invalid date ranges
  - Special characters
  - Duplicate data

---

## 📈 Coverage Goals

| Component | Target | Current | Status |
|-----------|--------|---------|--------|
| Data Collectors | >80% | ~85% | ✅ Excellent |
| Data Processors | >80% | TBD | 🚧 Pending |
| Data Loaders | >80% | TBD | 🚧 Pending |
| Features | >80% | TBD | 🚧 Pending |
| Models | >70% | TBD | 🚧 Pending |
| API | >85% | TBD | 🚧 Pending |
| **Overall** | **>70%** | TBD | 🎯 Target |

---

## 🐛 Debugging Failed Tests

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure src is in Python path
   export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
   ```

2. **Fixture Not Found**
   - Check `conftest.py` is present
   - Verify fixture is defined correctly
   - Use `pytest --fixtures` to list available fixtures

3. **Mock Not Working**
   - Verify patch path is correct
   - Check mock is setup before test execution
   - Use `mock.assert_called_once()` to debug

4. **File Permission Errors**
   - Use `tmp_path` fixture for temporary files
   - Clean up files in teardown if needed

---

## 🔄 CI/CD Integration (Future)

### GitHub Actions Workflow

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: pip install -r requirements-dev.txt
      - run: pytest --cov=src --cov-report=xml
      - uses: codecov/codecov-action@v3
```

---

## 📝 Contributing

### Adding New Tests

1. **Create test file:** Follow naming convention `test_*.py`
2. **Use fixtures:** Leverage shared fixtures from `conftest.py`
3. **Add docstrings:** Explain what each test verifies
4. **Run locally:** Ensure tests pass before committing
5. **Check coverage:** Aim for >80% coverage on new code

### Test Naming Convention

```python
# Format: test_<function>_<scenario>_<expected_result>

def test_download_stock_data_with_invalid_symbol_returns_none():
    """Test that invalid symbol returns None."""
    pass

def test_download_and_save_with_empty_list_raises_value_error():
    """Test that empty symbol list raises ValueError."""
    pass
```

---

## 📞 Support

**Questions or Issues?**
- Contact: Alex Chen (Lead QA Engineer)
- GitHub Issues: [Report bugs or test failures](https://github.com/kaangermiyann/nova_finance/issues)
- Slack: #qa-testing

---

**Last Updated:** 2024-12-21
**Next Review:** After completing Issue #2-5 (Data Pipeline)
**Status:** ✅ Data Collectors fully tested | 🚧 Other components pending
