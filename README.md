# BTC Trading Bot

Core Bitcoin trading bot implementation with modular strategy support and advanced risk management.

## Requirements

- Python 3.11+
- Redis (for caching)
- MongoDB (for storage)
- pip
- virtualenv

## Installation

1. Clone the repository:
```bash
git clone https://github.com/bimberus/BTC_trading_bot.git
cd BTC_trading_bot
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment:
```bash
cp .env.example .env
# Edit .env with your exchange API keys and settings
```

5. Install and start required services:
```bash
# Install Redis and MongoDB
# On Debian/Ubuntu:
sudo apt update
sudo apt install redis-server mongodb

# Start services
sudo systemctl start redis
sudo systemctl start mongodb
```

## Project Structure

```
.
├── bot/
│   ├── __init__.py
│   ├── core/           # Core bot functionality
│   ├── strategies/     # Trading strategies
│   ├── exchanges/      # Exchange connectors
│   └── utils/         # Utility functions
├── config/           # Configuration files
├── data/            # Data storage
├── logs/            # Log files
└── tests/           # Unit tests
```

## Features

- Multiple exchange support
- Pluggable trading strategies
- Real-time market data processing
- Advanced risk management
- Performance analytics
- Telegram notifications
- REST API for monitoring and control

## Configuration

### Environment Variables (.env)
```
EXCHANGE_API_KEY=your-api-key
EXCHANGE_SECRET=your-secret
TELEGRAM_BOT_TOKEN=your-bot-token
MAX_POSITION_SIZE=0.1
RISK_PERCENTAGE=1
```

### Trading Configuration (config/trading.yml)
```yaml
trading:
  exchanges:
    - name: binance
      enabled: true
      testnet: false
  
  strategies:
    - name: trend_following
      timeframe: 1h
      parameters:
        ma_period: 20
        stop_loss: 2.0
```

## Usage

1. Start the trading bot:
```bash
python -m bot.main
```

2. Start the API server:
```bash
python -m bot.api
```

3. Access the API at `http://localhost:8000`

## API Endpoints

- `GET /status` - Get bot status
- `GET /positions` - Current positions
- `POST /strategy` - Update strategy
- `POST /stop` - Stop the bot
- `GET /performance` - Get performance metrics

## Strategy Development

Create new strategies in `bot/strategies/`:

```python
from bot.core.strategy import BaseStrategy

class MyStrategy(BaseStrategy):
    def analyze(self, data):
        # Your analysis logic
        pass

    def generate_signals(self):
        # Signal generation
        pass
```

## Risk Management

Built-in risk management features:
- Position sizing
- Stop-loss orders
- Take-profit orders
- Maximum drawdown protection
- Daily loss limits

## Testing

Run tests with pytest:
```bash
pytest tests/
```

Run backtesting:
```bash
python -m bot.backtest \
    --strategy trend_following \
    --start-date 2023-01-01 \
    --end-date 2023-12-31
```

## Monitoring

- Check logs in `logs/trading.log`
- Monitor via Telegram bot
- Use API endpoints for status
- View metrics in web interface

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## Security

- Use secure API keys
- Enable 2FA on exchanges
- Regular security audits
- Monitor system logs
- Keep dependencies updated

## License

This project is private and confidential.
