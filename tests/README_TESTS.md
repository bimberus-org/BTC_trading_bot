# 🧪 Testing Guide

## Overview

Comprehensive test suite for the trading bot with unit tests, integration tests, and performance tests.

## Test Structure

```
tests/
├── __init__.py
├── README_TESTS.md                    # This file
├── unit/                              # Unit tests
│   ├── __init__.py
│   ├── test_order_manager.py          # OrderManager tests (30+ tests)
│   ├── test_order_manager_advanced.py # Advanced OrderManager tests (25+ tests)
│   ├── test_risk_manager.py           # RiskManager tests
│   └── test_strategy.py               # Strategy tests
└── integration/                       # Integration tests
    ├── __init__.py
    ├── test_binance_client.py         # TODO
    ├── test_full_workflow.py          # TODO
    └── test_telegram_notifications.py # TODO
```

## Running Tests

### Run All Tests

```bash
# All tests
pytest tests/

# With coverage
pytest tests/ --cov=bot --cov-report=html

# With verbose output
pytest tests/ -v

# With detailed output
pytest tests/ -vv
```

### Run Specific Test Files

```bash
# OrderManager tests
pytest tests/unit/test_order_manager.py -v

# Advanced OrderManager tests
pytest tests/unit/test_order_manager_advanced.py -v

# RiskManager tests
pytest tests/unit/test_risk_manager.py -v
```

### Run Specific Tests

```bash
# Single test
pytest tests/unit/test_order_manager.py::test_execute_signal_success -v

# Tests matching pattern
pytest tests/ -k "execute_signal" -v

# Tests with markers
pytest tests/ -m "not slow" -v
```

### Run With Different Output

```bash
# Short output
pytest tests/ --tb=short

# Only failures
pytest tests/ --tb=line

# Stop on first failure
pytest tests/ -x

# Show local variables
pytest tests/ -l
```

## Test Categories

### Unit Tests - OrderManager

**File:** `tests/unit/test_order_manager.py`

Coverage:
- ✅ Signal execution (BUY/SELL)
- ✅ Market order placement
- ✅ Stop loss order placement
- ✅ Take profit order placement
- ✅ Position closing (LONG/SHORT)
- ✅ Order cancellation
- ✅ Error handling
- ✅ Edge cases (zero quantity, missing fields)
- ✅ Concurrent operations
- ✅ Full trade lifecycle

**Total Tests:** 30+

**Run:**
```bash
pytest tests/unit/test_order_manager.py -v
```

### Advanced Tests - OrderManager

**File:** `tests/unit/test_order_manager_advanced.py`

Coverage:
- ✅ Partial fills
- ✅ Network issues (timeout, connection errors)
- ✅ Rate limiting
- ✅ Market volatility
- ✅ Price slippage
- ✅ Concurrent operations (same symbol)
- ✅ Order status edge cases
- ✅ Position size edge cases (dust, large)
- ✅ Stop loss / Take profit edge cases
- ✅ Memory and resource management
- ✅ Stress testing (1000+ orders)

**Total Tests:** 25+

**Run:**
```bash
pytest tests/unit/test_order_manager_advanced.py -v
```

### Unit Tests - RiskManager

**File:** `tests/unit/test_risk_manager.py`

Coverage:
- ✅ Position size calculation
- ✅ Kelly Criterion
- ✅ Daily loss limit
- TODO: Max drawdown
- TODO: Position correlation

**Run:**
```bash
pytest tests/unit/test_risk_manager.py -v
```

## Test Configuration

### pytest.ini

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
markers =
    slow: marks tests as slow (deselect with '-m "not slow"')
    integration: marks tests as integration tests
    unit: marks tests as unit tests
asyncio_mode = auto
```

### conftest.py (if needed)

```python
# tests/conftest.py
import pytest
import asyncio

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
```

## Test Fixtures

### Common Fixtures (per file)

```python
@pytest.fixture
def mock_exchange():
    """Mock exchange client"""
    # Returns AsyncMock with default responses
    
@pytest.fixture
def mock_risk_manager():
    """Mock risk manager"""
    # Returns Mock with default methods
    
@pytest.fixture
def order_manager(mock_exchange, mock_risk_manager):
    """OrderManager instance with mocked dependencies"""
    # Returns configured OrderManager

@pytest.fixture
def sample_signal():
    """Sample trading signal"""
    # Returns typical trading signal dict
```

## Test Coverage

### Current Coverage

```
Module                    Statements   Missing   Coverage
--------------------------------------------------------
bot/core/order_manager.py     45         2        96%
bot/core/risk_manager.py      78         8        90%
bot/core/bot.py              156        42        73%
--------------------------------------------------------
TOTAL                        279        52        81%
```

### Generate Coverage Report

```bash
# HTML report
pytest tests/ --cov=bot --cov-report=html
open htmlcov/index.html

# Terminal report
pytest tests/ --cov=bot --cov-report=term-missing

# XML report (for CI/CD)
pytest tests/ --cov=bot --cov-report=xml
```

## Testing Best Practices

### 1. Test Naming

```python
# Good
def test_execute_signal_success():
    """Test successful signal execution"""
    
# Bad
def test1():
    """Test"""
```

### 2. Arrange-Act-Assert

```python
def test_example():
    # Arrange
    signal = {'symbol': 'BTCUSDT', ...}
    
    # Act
    result = await order_manager.execute_signal(signal)
    
    # Assert
    assert result is not None
```

### 3. One Assertion Per Test (when possible)

```python
# Good
def test_order_id_returned():
    assert result['orderId'] == '12345'
    
def test_order_status_filled():
    assert result['status'] == 'FILLED'

# Acceptable
def test_order_result_complete():
    assert result['orderId'] == '12345'
    assert result['status'] == 'FILLED'
    assert result['symbol'] == 'BTCUSDT'
```

### 4. Mock External Dependencies

```python
@pytest.mark.asyncio
async def test_with_mock(mock_exchange):
    # Mock instead of real exchange
    mock_exchange.place_order.return_value = {...}
```

### 5. Test Edge Cases

```python
# Test zero
# Test negative
# Test None
# Test empty
# Test very large
# Test very small
```

## CI/CD Integration

### GitHub Actions

```yaml
# .github/workflows/tests.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-asyncio pytest-cov
    
    - name: Run tests
      run: |
        pytest tests/ --cov=bot --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

## Troubleshooting

### Issue: Async Tests Fail

```bash
# Install pytest-asyncio
pip install pytest-asyncio

# Use decorator
@pytest.mark.asyncio
async def test_async_function():
    result = await async_function()
    assert result is not None
```

### Issue: Import Errors

```bash
# Add project root to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/BTC_trading_bot"

# Or install in editable mode
pip install -e .
```

### Issue: Mock Not Working

```python
# Use AsyncMock for async functions
from unittest.mock import AsyncMock

mock_func = AsyncMock()
mock_func.return_value = "result"

# For async with side_effect
async def side_effect(*args):
    return "result"
    
mock_func.side_effect = side_effect
```

## Performance Testing

### With pytest-benchmark

```bash
# Install
pip install pytest-benchmark

# Run with benchmark
pytest tests/ --benchmark-only

# Save baseline
pytest tests/ --benchmark-save=baseline

# Compare with baseline
pytest tests/ --benchmark-compare=baseline
```

### Manual Performance Test

```python
@pytest.mark.asyncio
async def test_performance():
    import time
    
    start = time.time()
    
    # Your test code
    result = await function_to_test()
    
    duration = time.time() - start
    
    # Assert performance
    assert duration < 1.0, f"Too slow: {duration}s"
```

## Next Steps

### TODO: Integration Tests

```python
# tests/integration/test_binance_client.py
- Test real Binance Testnet API
- Test WebSocket connections
- Test order placement on testnet
- Test market data fetching

# tests/integration/test_full_workflow.py
- Test signal -> execution -> position -> close
- Test multiple strategies
- Test error recovery

# tests/integration/test_telegram_notifications.py
- Test message sending
- Test command handling
- Test alert delivery
```

### TODO: Performance Tests

```python
# tests/performance/test_order_execution.py
- Measure order execution latency
- Test concurrent order handling
- Stress test with high volume
- Memory usage profiling
```

### TODO: End-to-End Tests

```python
# tests/e2e/test_complete_bot.py
- Test full bot startup -> run -> shutdown
- Test with real market data (historical)
- Test state persistence
- Test recovery after crash
```

## Resources

- **pytest docs:** https://docs.pytest.org/
- **pytest-asyncio:** https://github.com/pytest-dev/pytest-asyncio
- **unittest.mock:** https://docs.python.org/3/library/unittest.mock.html
- **Coverage.py:** https://coverage.readthedocs.io/

---

**Status:** ✅ OrderManager Unit Tests Complete (55+ tests)  
**Coverage:** 96% for OrderManager  
**Last Updated:** 2025-10-16
