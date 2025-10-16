# BTC Trading Bot v2.0

Advanced Bitcoin trading bot implementation with modular strategy support, machine learning capabilities, and comprehensive risk management for Binance Futures.

## 🚀 Features

- **Multiple Trading Strategies**: Pluggable strategy system (Trend Following, Mean Reversion, ML-based)
- **Advanced Risk Management**: Position sizing, stop-loss, take-profit, daily loss limits, Kelly Criterion
- **Real-time Data**: WebSocket integration for low-latency market data
- **Machine Learning**: TensorFlow/Keras support for predictive models
- **Backtesting**: Test strategies on historical data before live trading
- **API & Monitoring**: REST API for control, Telegram notifications, performance analytics
- **Multi-Exchange**: Support for Binance, Bybit (extensible)
- **Production Ready**: Docker deployment, comprehensive logging, error handling

## 📋 Requirements

- Python 3.11+
- Redis (for caching and rate limiting)
- PostgreSQL (for trade history and analytics)
- Docker & Docker Compose (optional, recommended)

## 🔧 Installation

### Quick Start with Docker (Recommended)

1. Clone the repository:
```bash
git clone https://github.com/bimberus/BTC_trading_bot.git
cd BTC_trading_bot
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your API keys and settings
nano .env
```

3. Start all services:
```bash
docker-compose up -d
```

### Manual Installation

1. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Setup environment:
```bash
cp .env.example .env
# Configure your API keys in .env
```

4. Start required services:
```bash
# Redis
docker run -d -p 6379:6379 redis:7-alpine

# PostgreSQL
docker run -d -p 5432:5432 \
  -e POSTGRES_DB=trading_bot \
  -e POSTGRES_USER=trading_bot \
  -e POSTGRES_PASSWORD=your_password \
  postgres:15-alpine
```

## 📁 Project Structure

```
.
├── bot/
│   ├── core/              # Core trading engine
│   │   ├── bot.py         # Main bot orchestrator
│   │   ├── risk_manager.py    # Risk management system
│   │   └── order_manager.py   # Order execution
│   ├── strategies/        # Trading strategies
│   │   ├── base.py        # Base strategy interface
│   │   └── trend_following.py # EMA crossover strategy
│   ├── exchanges/         # Exchange connectors
│   │   ├── base.py        # Base exchange interface
│   │   └── binance_client.py  # Binance implementation
│   ├── api/              # REST API
│   │   └── server.py     # FastAPI server
│   ├── utils/            # Utilities
│   │   ├── logger.py     # Logging configuration
│   │   └── notifications.py   # Telegram notifications
│   ├── config.py         # Configuration management
│   └── main.py           # Entry point
├── config/               # Configuration files
│   └── trading.yml       # Trading parameters
├── data/                 # Data storage
│   ├── historical/       # Historical market data
│   └── cache/           # Redis cache
├── logs/                # Application logs
├── tests/               # Test suite
│   ├── unit/           # Unit tests
│   └── integration/    # Integration tests
├── requirements.txt     # Python dependencies
├── Dockerfile          # Docker image
├── docker-compose.yml  # Multi-container setup
└── .env.example        # Environment template
```

## 💡 Usage

### Running the Bot

**Direct execution:**
```bash
python -m bot.main
```

**With API server:**
```bash
# Terminal 1: Start the bot
python -m bot.main

# Terminal 2: Start API server
uvicorn bot.api.server:app --host 0.0.0.0 --port 8000
```

**Docker:**
```bash
docker-compose up
```

### API Endpoints

Access the interactive API documentation at `http://localhost:8000/docs`

Key endpoints:
- `GET /status` - Bot status and metrics
- `POST /start` - Start trading
- `POST /stop` - Stop trading
- `GET /positions` - Current positions
- `GET /balance` - Account balance
- `POST /strategy` - Add/modify strategy
- `GET /performance` - Performance analytics

## ⚙️ Configuration

### Environment Variables (.env)

```bash
# Exchange API (REQUIRED)
BINANCE_API_KEY=your_api_key
BINANCE_SECRET_KEY=your_secret_key
BINANCE_TESTNET=true  # Use testnet for development

# Database
POSTGRES_PASSWORD=secure_password
REDIS_HOST=localhost

# Telegram Notifications (Optional)
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Risk Management
MAX_POSITION_SIZE=0.1     # Maximum BTC per trade
RISK_PERCENTAGE=1.0       # Risk 1% per trade
MAX_DAILY_LOSS=5.0       # Stop if lose 5% daily
STOP_LOSS_PERCENTAGE=2.0
TAKE_PROFIT_PERCENTAGE=5.0

# Application
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### Strategy Configuration (config/trading.yml)

```yaml
trading:
  strategies:
    - name: trend_following
      enabled: true
      symbol: BTCUSDT
      timeframe: 5m
      parameters:
        fast_ema: 9
        slow_ema: 21
        rsi_period: 14
```

## 🎯 Strategy Development

Create custom strategies by extending `BaseStrategy`:

```python
from bot.strategies.base import BaseStrategy
from typing import List, Dict

class MyStrategy(BaseStrategy):
    def __init__(self, symbol: str, interval: str):
        super().__init__(name="MyStrategy", symbol=symbol, interval=interval)
    
    async def analyze(self) -> List[Dict]:
        """Analyze market and generate signals"""
        data = await self.get_market_data()
        
        # Your analysis logic
        if self._detect_opportunity(data):
            signal = {
                'symbol': self.symbol,
                'side': 'BUY',
                'entry_price': data[-1]['close'],
                'stop_loss': self.calculate_stop_loss(...),
                'take_profit': self.calculate_take_profit(...),
                'position_size': 0.01,
                'reason': 'My strategy signal'
            }
            return [signal]
        return []
    
    async def should_enter(self, data: Dict) -> bool:
        """Entry logic"""
        # Your entry conditions
        return True
    
    async def should_exit(self, position: Dict) -> bool:
        """Exit logic"""
        # Your exit conditions
        return False
```

### Available Strategies

1. **Trend Following** (`trend_following.py`)
   - EMA crossover (9/21)
   - RSI confirmation
   - ATR-based stop loss
   - 2:1 risk-reward ratio

2. **More strategies coming soon:**
   - Mean Reversion
   - Market Making
   - ML-based predictions
   - Arbitrage

## 🛡️ Risk Management

Built-in risk management features:

- **Position Sizing**: Automatic calculation based on risk percentage
- **Stop Loss**: ATR-based or percentage-based stops
- **Take Profit**: Risk-reward ratio targets (default 2:1)
- **Daily Loss Limit**: Automatic shutdown if daily loss exceeds threshold
- **Maximum Positions**: Limit concurrent open positions
- **Kelly Criterion**: Optional optimal position sizing

## 🧪 Testing

Run the test suite:

```bash
# All tests
pytest

# With coverage
pytest --cov=bot tests/

# Specific test file
pytest tests/unit/test_risk_manager.py

# Verbose output
pytest -v
```

## 📊 Backtesting

Coming soon - backtest strategies on historical data:

```bash
python -m bot.backtest \
    --strategy trend_following \
    --symbol BTCUSDT \
    --start-date 2024-01-01 \
    --end-date 2024-12-31 \
    --interval 5m
```

## 📈 Monitoring

### Logs

Check logs in real-time:
```bash
tail -f logs/trading_bot.log
tail -f logs/errors.log
```

### Telegram Notifications

Configure Telegram bot for real-time alerts:
1. Create bot via @BotFather
2. Get bot token
3. Get your chat ID from @userinfobot
4. Add to `.env` file

Notifications include:
- Bot start/stop
- Trade executions
- Errors and warnings
- Daily performance summaries

### API Monitoring

Access web interface at `http://localhost:8000`

Monitor via curl:
```bash
curl http://localhost:8000/status
curl http://localhost:8000/positions
curl http://localhost:8000/balance
```

## 🚨 Security Best Practices

⚠️ **IMPORTANT SECURITY NOTES:**

1. **Never commit API keys** - Always use `.env` file
2. **Enable IP Whitelist** on exchange API keys
3. **Enable 2FA** on exchange accounts
4. **Restrict API permissions** - Only enable Futures trading, no withdrawals
5. **Use testnet first** - Test thoroughly before live trading
6. **Regular security audits** - Monitor API activity
7. **Keep dependencies updated** - Run `pip list --outdated` regularly
8. **Secure your server** - Use firewall, SSH keys, fail2ban
9. **Monitor actively** - Set up alerts for unusual activity
10. **Start small** - Begin with minimal position sizes

## 🗺️ Roadmap

### Phase 1 - Core Infrastructure ✅
- [x] Modular architecture
- [x] Binance integration with WebSocket
- [x] Risk management system
- [x] Trend following strategy
- [x] REST API
- [x] Telegram notifications
- [x] Docker deployment

### Phase 2 - Advanced Features (In Progress)
- [ ] PostgreSQL integration for trade history
- [ ] More trading strategies (Mean Reversion, Grid Trading)
- [ ] Backtesting engine
- [ ] Paper trading mode
- [ ] Performance analytics dashboard
- [ ] Web UI (React/Next.js)

### Phase 3 - ML & Optimization
- [ ] ML-based price prediction (LSTM)
- [ ] Reinforcement learning for strategy optimization
- [ ] Sentiment analysis integration
- [ ] Auto-parameter optimization (Optuna)
- [ ] Portfolio optimization

### Phase 4 - Advanced Trading
- [ ] Multi-exchange support (Bybit, OKX, Kraken)
- [ ] Arbitrage strategies
- [ ] Market making
- [ ] Options trading
- [ ] DeFi integration

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is private and confidential.

## ⚠️ Disclaimer

**TRADING CRYPTOCURRENCY INVOLVES SUBSTANTIAL RISK OF LOSS.**

This software is provided for educational purposes only. Trading cryptocurrencies carries a high level of risk and may not be suitable for all investors. Before deciding to trade, you should carefully consider your investment objectives, level of experience, and risk appetite.

- Past performance is not indicative of future results
- Always use testnet before live trading
- Start with small amounts
- Never invest more than you can afford to lose
- The developers are not responsible for any financial losses

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review logs for error details

---

**Made with ❤️ for automated Bitcoin trading**
