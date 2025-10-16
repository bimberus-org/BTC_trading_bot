# Testing Guide - Binance Testnet

## 🧪 Step-by-Step Testing Instructions

### Step 1: Get Binance Testnet API Keys

1. **Visit Binance Futures Testnet:**
   ```
   https://testnet.binancefuture.com/
   ```

2. **Register/Login:**
   - Use GitHub or Google to sign in
   - No KYC required for testnet

3. **Generate API Key:**
   - Go to API Key section
   - Create new API key
   - Save both API Key and Secret Key
   - **Enable Futures trading permissions**

4. **Get Test Funds:**
   - Use the faucet to get 100,000 USDT test balance
   - Click "Get Test USDT" button
   - Funds appear instantly

### Step 2: Configure Environment

1. **Copy testnet configuration:**
   ```bash
   cd /home/bimbek/GitHubRepos/BTC_trading_bot
   cp .env.testnet .env
   ```

2. **Edit .env file:**
   ```bash
   nano .env
   ```

3. **Add your testnet API keys:**
   ```bash
   BINANCE_API_KEY=YOUR_ACTUAL_TESTNET_KEY_HERE
   BINANCE_SECRET_KEY=YOUR_ACTUAL_TESTNET_SECRET_HERE
   BINANCE_TESTNET=true
   ```

4. **Save and exit** (Ctrl+X, then Y, then Enter)

### Step 3: Test Connection

Test if your API keys work:

```bash
python -m bot.scripts.test_connection
```

**Expected output:**
```
================================================================================
BINANCE TESTNET CONNECTION TEST
================================================================================

📋 Configuration:
  Testnet: True
  API Key: abcd1234ef...
  Environment: development

🔌 Connecting to Binance...
✅ Connected successfully!

💰 Account Balance:
  USDT: 100000.00000000 (Available: 100000.00000000)

📊 Current Market Prices:
  BTCUSDT: $67,234.50
  ETHUSDT: $2,634.23

📈 Historical Data Test:
  Retrieved 10 candles
  Latest candle:
    Open: $67,230.00
    High: $67,250.00
    Low: $67,200.00
    Close: $67,234.50
    Volume: 123.4567

📍 Open Positions:
  No open positions

💵 Testnet Account Status:
  ✅ Ready to trade! Available: $100,000.00 USDT
  📝 You can place orders with this balance

================================================================================
CONNECTION TEST COMPLETE
================================================================================
```

### Step 4: Run Paper Trading

Test strategies without placing real orders:

**Basic test (60 minutes):**
```bash
python -m bot.scripts.paper_trade \
    --strategy trendfollowing \
    --symbol BTCUSDT \
    --interval 5m \
    --duration 60 \
    --check-interval 30
```

**Quick test (5 minutes, fast checks):**
```bash
python -m bot.scripts.paper_trade \
    --strategy trendfollowing \
    --symbol BTCUSDT \
    --interval 1m \
    --duration 5 \
    --check-interval 10
```

**Mean reversion test:**
```bash
python -m bot.scripts.paper_trade \
    --strategy meanreversion \
    --symbol ETHUSDT \
    --interval 15m \
    --duration 30
```

**Expected output:**
```
================================================================================
PAPER TRADING SESSION
(Signals will be generated but NO real orders will be placed)
================================================================================

📋 Configuration:
  Testnet: True
  Strategy: trendfollowing
  Symbol: BTCUSDT
  Interval: 5m
  Duration: 60 minutes
  Check interval: 30 seconds

🤖 Starting paper trading...
Press Ctrl+C to stop

[10:23:15] Check #1 (elapsed: 0.0min)
No signals from TrendFollowing

[10:23:45] Check #2 (elapsed: 0.5min)
✨ Signal detected from TrendFollowing!
================================================================================
📝 PAPER TRADE SIGNAL (NOT EXECUTED)
================================================================================
Time: 2025-10-16 10:23:45
Symbol: BTCUSDT
Side: BUY
Entry Price: $67,234.50
Stop Loss: $66,234.50
Take Profit: $69,234.50
Position Size: 0.0100
Reason: EMA crossover - Fast: 67245.23, Slow: 67123.45, RSI: 55.67

Risk: $1,000.00
Reward: $2,000.00
Risk:Reward Ratio: 1:2.00
================================================================================
```

### Step 5: Run Backtest on Recent Data

Test strategy performance on historical data:

```bash
python -m bot.scripts.run_backtest \
    --strategy trendfollowing \
    --symbol BTCUSDT \
    --interval 5m \
    --start-date 2024-10-01 \
    --end-date 2024-10-15 \
    --capital 100000 \
    --show-trades
```

### Step 6: Live Testing (Careful!)

⚠️ **WARNING: This will place REAL TESTNET orders!**

Only proceed after:
- ✅ Connection test passed
- ✅ Paper trading looks good
- ✅ Backtest shows positive results

**Conservative live test:**
```bash
# Edit bot/main.py to use small position sizes
# Then run:
python -m bot.main
```

## 📊 Monitoring During Tests

### Check Logs
```bash
# Real-time log monitoring
tail -f logs/trading_bot.log

# Check errors
tail -f logs/errors.log
```

### Check Positions on Binance
- Visit: https://testnet.binancefuture.com/
- Go to "Positions" tab
- View open orders and filled orders

### API Endpoints (if running)
```bash
# Check bot status
curl http://localhost:8000/status

# Check positions
curl http://localhost:8000/positions

# Check balance
curl http://localhost:8000/balance
```

## 🔍 Troubleshooting

### "API key not found" or "Invalid API key"
**Solution:**
- Verify you're using TESTNET keys, not mainnet
- Check keys are correctly copied (no spaces)
- Ensure API key has Futures trading enabled
- Try regenerating keys on testnet

### "Insufficient balance"
**Solution:**
- Go to testnet faucet and get test funds
- Wait a few seconds and try again
- Check balance with test_connection.py

### "Connection timeout"
**Solution:**
- Check internet connection
- Verify firewall isn't blocking Binance
- Try again in a few minutes

### "No signals generated"
**Solution:**
- Market conditions might not match strategy
- Try different timeframe (e.g., 1m instead of 5m)
- Wait longer or reduce check interval
- Try mean reversion if market is sideways

### Strategy keeps losing in backtest
**Solution:**
- Normal - not all periods are profitable
- Try different date ranges
- Test multiple strategies
- Adjust strategy parameters
- Markets change - a losing strategy might win later

## ✅ Success Indicators

You're ready for careful live testing when:

1. ✅ Connection test passes
2. ✅ Paper trading generates reasonable signals
3. ✅ Backtest shows >50% win rate
4. ✅ Backtest shows positive total P&L
5. ✅ Sharpe ratio > 1.0
6. ✅ Max drawdown < 20%
7. ✅ You understand the strategy logic
8. ✅ Risk management is configured conservatively

## 📝 Test Checklist

- [ ] Got Binance testnet account
- [ ] Generated API keys
- [ ] Got test funds (100k USDT)
- [ ] Configured .env file
- [ ] Connection test passed
- [ ] Paper trading runs without errors
- [ ] Backtest completed successfully
- [ ] Reviewed backtest results
- [ ] Understand strategy signals
- [ ] Ready for live testnet trading

## 🎯 Next Steps After Successful Testing

1. **Test with different strategies** (mean reversion, grid)
2. **Test on different symbols** (ETHUSDT, BNBUSDT)
3. **Test on different timeframes** (1m, 15m, 1h)
4. **Fine-tune parameters** based on results
5. **Monitor for at least 24 hours** on testnet
6. **Document what works and what doesn't**
7. **Only then consider mainnet** with MINIMAL amounts

## ⚠️ Important Reminders

- **TESTNET ≠ MAINNET**: Performance may differ
- **Start small**: Even on mainnet, start with tiny positions
- **Never risk more** than you can afford to lose
- **Monitor constantly** in the beginning
- **Paper trade first**, always
- **Test extensively** before going live
- **Keep learning** and improving strategies

---

**Questions?** Check logs, review code, test more! 🚀
