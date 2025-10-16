# 🚀 New Features Quick Start

## ✨ Nowe Funkcje - Szybki Start

Bot został rozszerzony o 3 główne systemy:
1. **Database Persistence** - Zapis wszystkich danych
2. **Prometheus Monitoring** - Metryki w czasie rzeczywistym
3. **Enhanced Backtesting** - Zaawansowane testy strategii

---

## ⚡ 5-Minute Setup

### 1. Start PostgreSQL

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot

# Start database
docker compose up -d postgres

# Initialize tables (tylko raz)
source venv/bin/activate
python3 -m bot.scripts.init_database
```

### 2. Start Bot

```bash
# Bot automatycznie zapisuje wszystko do bazy
ENV_FILE=.env.demo python3 -m bot.main
```

### 3. View Statistics

```bash
# W drugim terminalu
python3 -m bot.scripts.view_stats
```

### 4. View Metrics

Otwórz w przeglądarce: `http://localhost:8000/metrics`

---

## 📊 Co Zobaczysz

### Database Statistics

```
📊 Overall Statistics (Last 30 days)
Total Positions: 0
Win Rate: N/A

📡 Recent Signals (Last 10)
[Lista sygnałów z timestampami]

💼 Recent Positions (Last 10)
[Lista pozycji z P&L]

🎯 Open Positions
[Aktualne otwarte pozycje]

📈 Today's Performance
Trades: 0
P&L: $0.00
```

### Prometheus Metrics

```
# HELP trading_signals_generated_total Total trading signals
trading_signals_generated_total{strategy="TrendFollowing",symbol="BTCUSDT"} 5

# HELP trading_daily_pnl Daily realized P&L
trading_daily_pnl 150.50

# HELP trading_open_positions_count Current open positions
trading_open_positions_count{symbol="BTCUSDT",side="LONG"} 1

# ... i wiele więcej
```

---

## 🎯 Common Tasks

### Check Health

```python
from bot.monitoring.health import HealthCheck

health = HealthCheck()
status = await health.check_all(
    exchange_client=exchange,
    database_manager=db,
    notification_manager=telegram
)

print(status['healthy'])  # True/False
```

### Query Database

```python
from bot.storage.database import DatabaseManager

db = DatabaseManager()

# Get last 10 signals
signals = db.get_signals(limit=10)

# Get today's stats
stats = db.calculate_daily_metrics()

# Get open positions
positions = db.get_open_positions()
```

### Run Enhanced Backtest

```python
from bot.backtesting.enhanced_backtest import EnhancedBacktest

backtest = EnhancedBacktest(initial_capital=10000)

# Walk-forward analysis
results = backtest.walk_forward_analysis(
    strategy, 
    data,
    train_period_days=180,
    test_period_days=30
)

print(f"Avg Return: {results['average_return_pct']:.2f}%")
print(f"Consistency: {results['consistent_profit']:.1%}")
```

---

## 📚 Full Documentation

- **PERSISTENCE_MONITORING_GUIDE.md** - Szczegółowy przewodnik
- **IMPLEMENTATION_SUMMARY.md** - Podsumowanie implementacji
- **DEMO_TEST_SUMMARY.md** - Testy demo

---

## 🆘 Troubleshooting

### Database not connecting?

```bash
# Check PostgreSQL
docker ps | grep postgres

# Restart
docker compose restart postgres
```

### Port 8000 already in use?

```bash
# Find process
netstat -tlnp | grep 8000

# Kill it or change METRICS_PORT in config
```

### Tables don't exist?

```bash
# Re-initialize
python3 -m bot.scripts.init_database
```

---

## 🎉 Ready to Go!

Bot teraz automatycznie:
- ✅ Zapisuje wszystkie sygnały do bazy
- ✅ Śledzi transakcje i pozycje
- ✅ Eksponuje metryki Prometheus
- ✅ Monitoruje zdrowie systemu
- ✅ Umożliwia zaawansowane backtesting

**Start trading with confidence!** 🚀
