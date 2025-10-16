# BTC Trading Bot v2.0

> **Current Status:** 🔄 Phase 3 - Performance benchmarks running on Raspberry Pi 4 (7-day test)  
> **Last Updated:** 2025-10-16  
> **Test Coverage:** 100% core components ✅

Advanced Bitcoin trading bot implementation with modular strategy support, machine learning capabilities, and comprehensive risk management for Binance Futures.

## 📊 Project Status

### ✅ Completed Phases

- **Phase 1: Core Infrastructure** - Modular architecture, exchange integration, risk management
- **Phase 2: Stabilization** - Prometheus metrics, database persistence, graceful shutdown
- **Phase 3: Testing** - 100% unit test coverage, integration tests, performance benchmarks

### 🔄 Current Phase

**Performance Testing & Monitoring**
- 7-day benchmark test running on Raspberry Pi 4 (24/7)
- Comparing 4 trading strategies with real market data
- Next: Grafana dashboard setup for visualization

### 📋 Next Steps

1. Configure Grafana dashboard (local setup ready)
2. Analyze 7-day benchmark results
3. Implement advanced risk controls
4. Extended paper trading with best strategy

**For detailed status and resume instructions, see:** [`PROJECT_STATUS_AND_RESUME.md`](PROJECT_STATUS_AND_RESUME.md)

---

## 🚀 Features

- **Multiple Trading Strategies**: Trend Following, Mean Reversion, Breakout, ML-based (4 strategies tested)
- **Advanced Risk Management**: Position sizing, stop-loss, take-profit, daily loss limits, Kelly Criterion
- **Real-time Data**: WebSocket integration for low-latency market data
- **Comprehensive Testing**: 100% core test coverage, integration tests, 7-day live benchmarks
- **Database Persistence**: PostgreSQL for all trades, signals, and bot state recovery
- **Monitoring & Alerts**: Prometheus metrics, structured logging, Telegram notifications
- **Performance Analytics**: Sharpe ratio, max drawdown, win rate, P&L tracking
- **Production Ready**: Docker deployment, graceful shutdown, auto-backup scripts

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
docker compose up -d
```

**Note:** Use `docker compose` (not `docker-compose`) - this is the modern Docker Compose V2 syntax.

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
BTC_trading_bot/
├── tradingbot/              # Main application package
│   ├── core/                # Core trading engine
│   │   ├── bot.py           # Main orchestrator
│   │   ├── order_manager.py # Order execution (98% tested)
│   │   ├── risk_manager.py  # Risk management (95% tested)
│   │   └── shutdown_handler.py # Graceful shutdown
│   ├── strategies/          # Trading strategies
│   │   ├── base.py          # Base strategy interface
│   │   ├── trend_following.py # EMA crossover
│   │   ├── mean_reversion.py  # Mean reversion
│   │   ├── breakout.py      # Breakout strategy
│   │   └── ml_strategy.py   # ML-based (experimental)
│   ├── exchanges/           # Exchange connectors
│   │   └── binance_client.py # Binance integration
│   ├── database/            # Data persistence
│   │   ├── models.py        # SQLAlchemy models
│   │   └── repository.py    # Data access layer
│   ├── monitoring/          # Monitoring & metrics
│   │   ├── prometheus_metrics.py # 15+ custom metrics
│   │   └── health_check.py  # System health
│   ├── utils/               # Utilities
│   │   ├── logger.py        # Structured logging (JSON)
│   │   └── notifications.py # Telegram alerts
│   └── scripts/             # CLI scripts
│       ├── paper_trade.py   # Paper trading mode
│       ├── backtest.py      # Backtesting engine
│       ├── benchmark.py     # Performance benchmarks
│       └── view_stats.py    # Statistics viewer
├── tests/                   # Test suite (100% core coverage)
│   ├── unit/                # Unit tests (78 tests)
│   ├── integration/         # Integration tests (35 tests)
│   └── backtests/           # Backtest scenarios
├── config/                  # Configuration
│   ├── grafana/             # Grafana dashboards
│   │   └── dashboards/      # JSON dashboard definitions
│   ├── trading.yml          # Strategy parameters
│   └── prometheus.yml       # Metrics configuration
├── data/                    # Data storage
│   ├── historical/          # Historical market data
│   └── backtest_results/    # Backtest outputs
├── logs/                    # Application logs
├── scripts/                 # Utility scripts
│   ├── backup_config.sh     # Automated backups
│   └── deploy_to_pi.sh      # Raspberry Pi deployment
├── docker-compose.yml       # Services orchestration
├── requirements.txt         # Python dependencies
├── pytest.ini               # Test configuration
└── .env.example             # Environment template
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
docker compose up -d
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

Currently implemented and tested:

1. **Trend Following** (`trend_following.py`)
   - EMA crossover (9/21)
   - RSI confirmation
   - ATR-based stop loss
   - 2:1 risk-reward ratio

2. **Mean Reversion** (`mean_reversion.py`)
   - Bollinger Bands (20, 2)
   - RSI oversold/overbought
   - Mean reversion targets

3. **Breakout Strategy** (`breakout.py`)
   - Support/resistance levels
   - Volume confirmation
   - Momentum indicators

4. **ML Strategy** (`ml_strategy.py`) - Experimental
   - LSTM price prediction
   - Feature engineering
   - Signal filtering

All strategies are currently being benchmarked in a 7-day live test on Raspberry Pi 4.

## 🛡️ Risk Management

Built-in risk management features:

- **Position Sizing**: Automatic calculation based on risk percentage
- **Stop Loss**: ATR-based or percentage-based stops
- **Take Profit**: Risk-reward ratio targets (default 2:1)
- **Daily Loss Limit**: Automatic shutdown if daily loss exceeds threshold
- **Maximum Positions**: Limit concurrent open positions
- **Kelly Criterion**: Optional optimal position sizing

## 🧪 Testing

### Test Coverage: 100% Core Components ✅

Run the test suite:

```bash
# All tests (113 total: 78 unit + 35 integration)
pytest

# With coverage report
pytest --cov=tradingbot tests/

# Specific test suite
pytest tests/unit/              # Unit tests only
pytest tests/integration/       # Integration tests only

# Specific test file
pytest tests/unit/test_risk_manager.py
pytest tests/unit/test_order_manager.py

# Verbose output with details
pytest -v -s

# Quick validation
./quick_test.sh
```

### Test Results Summary

- **Unit Tests:** 78 tests, 100% passing
  - `test_order_manager.py` - 25 tests (98% coverage)
  - `test_risk_manager.py` - 15 tests (95% coverage)
  - `test_strategy.py` - 20 tests (100% coverage)
  - `test_database.py` - 18 tests (100% coverage)

- **Integration Tests:** 35 tests, 100% passing
  - `test_binance_client.py` - API integration
  - `test_full_workflow.py` - End-to-end scenarios
  - `test_telegram_notifications.py` - Alert system
  - `test_database_persistence.py` - Data persistence

- **Performance Tests:** Currently running on Raspberry Pi 4
  - 7-day continuous benchmark
  - Real market data from Binance Testnet
  - Comparing all 4 strategies

## 📊 Backtesting & Benchmarking

### Backtest Engine ✅

Test strategies on historical data:

```bash
# Run backtest for a specific strategy
python -m tradingbot.scripts.backtest \
    --strategy trend_following \
    --symbol BTCUSDT \
    --days 30 \
    --interval 5m

# Extended backtest with walk-forward analysis
python -m tradingbot.scripts.backtest \
    --strategy mean_reversion \
    --days 90 \
    --walk-forward \
    --window 30
```

### Performance Benchmarks ✅

Compare all strategies:

```bash
# Run benchmark comparing all strategies
python -m tradingbot.scripts.benchmark \
    --strategies all \
    --duration 1440  # 24 hours in minutes

# 7-day benchmark (currently running on Raspberry Pi)
python -m tradingbot.scripts.benchmark \
    --strategies all \
    --duration 10080  # 7 days

# View benchmark results
python -m tradingbot.scripts.view_benchmark_results
```

**Current Status:** 7-day benchmark test running on Raspberry Pi 4 (started 2025-10-16)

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

### Monitoring Stack

**Prometheus Metrics** (http://localhost:9090)
- 15+ custom trading metrics
- API latency tracking
- Signal generation rates
- System health indicators

**Grafana Dashboards** (http://localhost:3000)
```bash
# Start Grafana and Prometheus
docker compose up -d grafana prometheus

# Access Grafana
# Browser: http://localhost:3000
# Default login: admin/admin

# Pre-configured dashboards:
# - Trading Overview
# - Performance Metrics
# - System Health
```

**CLI Monitoring:**
```bash
# View bot status
python -m tradingbot.scripts.health_check

# View statistics
python -m tradingbot.scripts.view_stats

# View positions
curl http://localhost:8000/positions

# View balance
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

### ✅ Phase 1 - Core Infrastructure (COMPLETED)
- [x] Modular architecture with strategy system
- [x] Binance integration with WebSocket
- [x] Advanced risk management (Kelly Criterion, daily limits)
- [x] Multiple trading strategies (4 implemented)
- [x] REST API with FastAPI
- [x] Telegram notifications
- [x] Docker deployment

### ✅ Phase 2 - Stabilization & Testing (COMPLETED)
- [x] PostgreSQL integration for persistence
- [x] Prometheus metrics (15+ custom metrics)
- [x] Structured logging (JSON format)
- [x] Graceful shutdown & recovery
- [x] Automated backups
- [x] 100% unit test coverage (78 tests)
- [x] Integration test suite (35 tests)
- [x] Backtesting engine with walk-forward analysis
- [x] Paper trading mode
- [x] Performance benchmark system

### 🔄 Phase 3 - Live Testing & Monitoring (IN PROGRESS)
- [x] 7-day performance benchmarks (running on Raspberry Pi)
- [x] Real-world data collection
- [ ] **Grafana dashboard setup (NEXT STEP)**
- [ ] Extended paper trading analysis
- [ ] Strategy optimization based on results

### 📋 Phase 4 - Advanced Features (PLANNED)
- [ ] Advanced risk controls (trailing stops, partial TP)
- [ ] Web UI dashboard (React/Next.js)
- [ ] ML model improvements (LSTM optimization)
- [ ] Sentiment analysis integration
- [ ] Auto-parameter optimization (Optuna)

### 📋 Phase 5 - Production Ready (PLANNED)
- [ ] Multi-exchange support (Bybit, OKX)
- [ ] CI/CD pipeline
- [ ] Enhanced security (2FA, API restrictions)
- [ ] Cloud deployment (Railway/VPS)
- [ ] Comprehensive documentation

**For detailed roadmap, see:** [`DEVELOPMENT_ROADMAP.md`](DEVELOPMENT_ROADMAP.md)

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

## 📞 Support & Documentation

### Key Documentation Files

- **[PROJECT_STATUS_AND_RESUME.md](PROJECT_STATUS_AND_RESUME.md)** - Current status, resume instructions, troubleshooting
- **[DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md)** - Detailed roadmap with priorities
- **[QUICK_START.md](QUICK_START.md)** - Quick start guide
- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - Testing documentation
- **[PERFORMANCE_BENCHMARKS_GUIDE.md](PERFORMANCE_BENCHMARKS_GUIDE.md)** - Benchmark system guide
- **[GRAFANA_SETUP.md](GRAFANA_SETUP.md)** - Grafana dashboard setup
- **[CLOUD_DEPLOYMENT_OPTIONS.md](CLOUD_DEPLOYMENT_OPTIONS.md)** - Cloud deployment options

### Getting Help

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check documentation files above
- Review logs: `logs/trading_bot.log`
- Check Docker logs: `docker compose logs -f`

### Project Status

**Current Phase:** Performance testing & monitoring setup  
**Test Coverage:** 100% core components (113 tests passing)  
**Active Tests:** 7-day benchmark on Raspberry Pi 4  
**Next Step:** Grafana dashboard configuration  

---

**Made with ❤️ for automated Bitcoin trading**  
**Last Updated:** 2025-10-16
