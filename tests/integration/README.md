# Integration Tests

Integration tests verify that components work together correctly and integrate with external services.

## Test Files

### 1. test_binance_client.py
Tests real Binance API integration:
- Connection and authentication
- Account operations (balance, positions)
- Market data (ticker, klines)
- Order operations (place, cancel)
- WebSocket streaming
- Error handling
- Performance and rate limiting

### 2. test_telegram_notifications.py
Tests Telegram bot integration:
- Basic message sending (info, warning, error, success)
- Trade notifications
- Error notifications
- Message formatting (HTML, special characters)
- Performance and latency
- Error handling
- Real-world scenarios

### 3. test_database_persistence.py
Tests PostgreSQL database integration:
- Connection and sessions
- Signal persistence
- Trade persistence
- Bot state persistence
- Performance metrics
- Transactions and rollback
- Performance
- Cleanup operations

### 4. test_full_workflow.py
End-to-end workflow tests:
- Complete signal-to-execution flow
- Data persistence throughout lifecycle
- Error recovery mechanisms
- Multi-component integration
- Performance of integrated system
- Real-world scenarios (daily session, position monitoring)

## Requirements

### For Binance Tests
- Binance Testnet API credentials
- Set `BINANCE_TESTNET=true` in `.env`
- Network connectivity to Binance Testnet

### For Telegram Tests
- Telegram bot token
- Telegram chat ID
- Network connectivity to Telegram API

### For Database Tests
- PostgreSQL database running
- Database credentials configured
- Tables initialized

### For Full Workflow Tests
- All of the above

## Running Integration Tests

### Run All Integration Tests
```bash
pytest tests/integration/ -v
```

### Run Specific Test File
```bash
pytest tests/integration/test_binance_client.py -v
pytest tests/integration/test_telegram_notifications.py -v
pytest tests/integration/test_database_persistence.py -v
pytest tests/integration/test_full_workflow.py -v
```

### Run Specific Test Class
```bash
pytest tests/integration/test_binance_client.py::TestBinanceClientConnection -v
pytest tests/integration/test_full_workflow.py::TestCompleteSignalFlow -v
```

### Run with Markers
```bash
# Run only integration tests
pytest -m integration -v

# Run only e2e tests
pytest -m e2e -v

# Run only database tests
pytest -m database -v
```

### Run with Coverage
```bash
pytest tests/integration/ --cov=bot --cov-report=html -v
```

## Test Markers

- `@pytest.mark.integration` - All integration tests
- `@pytest.mark.e2e` - End-to-end workflow tests
- `@pytest.mark.database` - Database-specific tests
- `@pytest.mark.asyncio` - Async tests

## Configuration

Integration tests use the same configuration as the bot (`config/settings.py`).

### Required Environment Variables
```bash
# Binance
BINANCE_API_KEY=your_testnet_api_key
BINANCE_SECRET_KEY=your_testnet_secret
BINANCE_TESTNET=true

# Telegram
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=trading_bot
POSTGRES_PASSWORD=your_password
POSTGRES_DB=trading_bot
```

## Test Data Cleanup

Integration tests create real data in external systems:

### Binance Testnet
- Orders are cancelled after tests
- Testnet resets periodically (no cleanup needed)

### Telegram
- Messages persist in chat history
- Manual cleanup if needed

### Database
- Test data persists by default for inspection
- Add cleanup in test teardown if needed:
```python
@pytest.fixture
def db_manager():
    db = DatabaseManager()
    yield db
    # Optional: Clean up test data
    with db.get_session() as session:
        session.query(Signal).filter(
            Signal.strategy_name.like('%Test%')
        ).delete()
```

## Troubleshooting

### Connection Errors
- Verify network connectivity
- Check API credentials
- Confirm services are running (PostgreSQL, etc.)

### Rate Limiting
- Binance has rate limits: wait between tests or reduce request count
- Telegram has rate limits: tests include delays

### Test Failures
- Check logs for detailed error messages
- Verify external services are accessible
- Ensure testnet mode is enabled for Binance
- Confirm database tables are initialized

## Best Practices

1. **Always use Testnet** - Never run integration tests against Binance mainnet
2. **Keep tests independent** - Each test should work in isolation
3. **Handle rate limits** - Add appropriate delays
4. **Clean up resources** - Cancel orders, close connections
5. **Use fixtures** - Share setup code via fixtures
6. **Test error paths** - Include error and edge case scenarios
7. **Monitor test data** - Periodically clean up test data from database

## Performance Guidelines

Integration tests are slower than unit tests:
- Binance API calls: 100-500ms each
- Telegram API calls: 100-300ms each
- Database operations: 10-100ms each
- Full workflow: 1-5 seconds

Total test suite should complete in under 5 minutes.

## CI/CD Integration

For CI/CD pipelines:

```yaml
# GitHub Actions example
- name: Run Integration Tests
  env:
    BINANCE_TESTNET: true
    BINANCE_API_KEY: ${{ secrets.BINANCE_TESTNET_KEY }}
    BINANCE_SECRET_KEY: ${{ secrets.BINANCE_TESTNET_SECRET }}
    TELEGRAM_BOT_TOKEN: ${{ secrets.TELEGRAM_BOT_TOKEN }}
    TELEGRAM_CHAT_ID: ${{ secrets.TELEGRAM_CHAT_ID }}
  run: |
    pytest tests/integration/ -v --maxfail=3
```

## Next Steps

After integration tests pass:
1. Run backtests on historical data
2. Start paper trading session
3. Monitor performance metrics
4. Gradually increase position sizes
5. Move to production with small capital
