# Usage Guide

## Quick Start Examples

### 1. Running Backtests

Test your strategies on historical data before live trading.

**Basic backtest:**
```bash
python -m bot.scripts.run_backtest \
    --strategy trendfollowing \
    --symbol BTCUSDT \
    --interval 5m \
    --start-date 2024-01-01 \
    --end-date 2024-01-31 \
    --show-trades
```

**Advanced backtest with custom parameters:**
```bash
python -m bot.scripts.run_backtest \
    --strategy meanreversion \
    --symbol ETHUSDT \
    --interval 15m \
    --start-date 2024-01-01 \
    --end-date 2024-03-31 \
    --capital 50000 \
    --commission 0.0004 \
    --slippage 0.0001 \
    --show-trades \
    --output results/backtest_results.json
```

**Grid trading backtest:**
```bash
python -m bot.scripts.run_backtest \
    --strategy grid \
    --symbol BTCUSDT \
    --interval 5m \
    --start-date 2024-10-01 \
    --end-date 2024-10-15
```

### 2. Training ML Models

Train LSTM models on historical data for price predictions.

**Basic training:**
```bash
python -m bot.scripts.train_ml_model \
    --symbol BTCUSDT \
    --interval 15m \
    --start-date 2024-01-01 \
    --end-date 2024-10-15 \
    --epochs 50
```

**Advanced training with custom parameters:**
```bash
python -m bot.scripts.train_ml_model \
    --symbol BTCUSDT \
    --interval 15m \
    --start-date 2023-01-01 \
    --end-date 2024-10-15 \
    --sequence-length 60 \
    --lstm-units 256 \
    --dropout 0.3 \
    --epochs 100 \
    --batch-size 64 \
    --model-path models/btc_lstm_advanced.h5 \
    --test-predictions
```

### 3. Running Live Bot

**Start bot with default strategy:**
```bash
python -m bot.main
```

**Start with ML strategy:**
Edit `bot/main.py` to use MLStrategy:
```python
from bot.strategies.ml_strategy import MLStrategy

# In main() function:
ml_strategy = MLStrategy(
    symbol="BTCUSDT",
    interval="15m",
    model_path="models/lstm_model.h5",
    confidence_threshold=0.7
)
await bot.add_strategy(ml_strategy)
```

### 4. API Control

**Start API server:**
```bash
uvicorn bot.api.server:app --host 0.0.0.0 --port 8000
```

**API Examples:**

Check bot status:
```bash
curl http://localhost:8000/status
```

Get current positions:
```bash
curl http://localhost:8000/positions
```

Get account balance:
```bash
curl http://localhost:8000/balance
```

Add new strategy:
```bash
curl -X POST http://localhost:8000/strategy \
  -H "Content-Type: application/json" \
  -d '{
    "name": "trendfollowing",
    "symbol": "ETHUSDT",
    "interval": "5m"
  }'
```

Start/Stop bot:
```bash
curl -X POST http://localhost:8000/start
curl -X POST http://localhost:8000/stop
```

## Strategy Comparison

### Trend Following
Best for: Strong trending markets
- Uses EMA crossover (9/21)
- RSI confirmation
- ATR-based stops
- Default interval: 5m

### Mean Reversion
Best for: Range-bound, sideways markets
- Bollinger Bands (20, 2.0 std)
- RSI for extreme detection
- Targets mean (middle band)
- Default interval: 15m

### Grid Trading
Best for: Choppy, oscillating markets
- Places multiple buy/sell orders
- Profits from price oscillations
- Requires careful tuning
- Default interval: 5m

### ML Strategy
Best for: All market conditions (with proper training)
- LSTM price predictions
- Technical confirmation
- Confidence-based position sizing
- Default interval: 15m

## Performance Metrics Explained

- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Total wins / Total losses (>1.0 is profitable)
- **Sharpe Ratio**: Risk-adjusted returns (>1.0 is good, >2.0 excellent)
- **Sortino Ratio**: Like Sharpe but only penalizes downside volatility
- **Max Drawdown**: Largest peak-to-trough decline

## Tips for Better Results

1. **Backtest Extensively**: Test strategies on at least 3-6 months of data
2. **Use Multiple Timeframes**: Test on different intervals (5m, 15m, 1h)
3. **Walk-Forward Testing**: Train on old data, test on recent data
4. **Start Small**: Begin with minimal position sizes in live trading
5. **Monitor Closely**: Watch the first few trades carefully
6. **Adjust Parameters**: Fine-tune based on backtest results
7. **ML Models**: Retrain periodically on recent data
8. **Risk Management**: Never risk more than 1-2% per trade

## Troubleshooting

**"No data loaded"**
- Check your internet connection
- Verify Binance API keys are set
- Try with `--no-cache` flag

**"Model not found"**
- Train ML model first with `train_ml_model.py`
- Check model path is correct

**"Insufficient capital"**
- Reduce position sizes in strategy
- Increase initial capital in backtest

**"API connection error"**
- Check `.env` file configuration
- Verify API keys are valid
- Enable testnet for development

