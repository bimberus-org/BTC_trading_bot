# 🗄️ Database Persistence & Monitoring Guide

## 📋 Overview

Bot teraz posiada kompletny system persistence, monitoring i enhanced backtesting!

### ✨ Nowe Funkcje

1. **Database Persistence** - Wszystkie sygnały, transakcje i pozycje są zapisywane
2. **Prometheus Metrics** - Metryki w czasie rzeczywistym
3. **Health Checks** - Monitoring zdrowia komponentów
4. **Enhanced Backtesting** - Walk-forward analysis i Monte Carlo simulation
5. **Statistics Dashboard** - Przegląd statystyk z bazy danych

---

## 🚀 Quick Start

### 1. Inicjalizacja Bazy Danych

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
source venv/bin/activate

# Inicjalizuj bazę danych (tworzy tabele)
python3 -m bot.scripts.init_database
```

**Utworzone tabele:**
- `signals` - Sygnały z strategii
- `trades` - Wykonane transakcje  
- `positions` - Pozycje tradingowe
- `bot_state` - Stan bota (do recovery)
- `performance_metrics` - Metryki wydajności
- `backtest_results` - Wyniki backtestów

### 2. Uruchom Bota z Persistence

```bash
# Bot automatycznie zapisuje wszystko do bazy
ENV_FILE=.env.demo python3 -m bot.main
```

### 3. Sprawdź Statystyki

```bash
# Przegląd wszystkich statystyk
python3 -m bot.scripts.view_stats
```

---

## 📊 Database Models

### Signal (Sygnały Tradingowe)

```python
{
    'id': 1,
    'timestamp': '2025-10-16 14:30:00',
    'strategy_name': 'TrendFollowing',
    'symbol': 'BTCUSDT',
    'signal_type': 'BUY',
    'entry_price': 111500.00,
    'stop_loss': 110000.00,
    'take_profit': 114000.00,
    'position_size': 0.001,
    'confidence': 0.85,
    'reason': 'EMA crossover + RSI confirmation',
    'executed': True
}
```

### Trade (Transakcje)

```python
{
    'id': 1,
    'order_id': 'BIN123456',
    'symbol': 'BTCUSDT',
    'side': 'BUY',
    'status': 'FILLED',
    'quantity': 0.001,
    'price': 111500.00,
    'commission': 0.1115,
    'filled_at': '2025-10-16 14:30:05'
}
```

### Position (Pozycje)

```python
{
    'id': 1,
    'position_id': 'POS_20251016_001',
    'symbol': 'BTCUSDT',
    'side': 'LONG',
    'status': 'CLOSED',
    'entry_price': 111500.00,
    'exit_price': 113000.00,
    'realized_pnl': 1.50,
    'realized_pnl_percentage': 1.35,
    'duration_seconds': 3600,
    'strategy_name': 'TrendFollowing'
}
```

---

## 📈 Prometheus Metrics

### Endpoint

```
http://localhost:8000/metrics
```

### Dostępne Metryki

#### Counters (zawsze rosną)
- `trading_signals_generated_total` - Wygenerowane sygnały
- `trading_signals_executed_total` - Wykonane sygnały
- `trading_signals_rejected_total` - Odrzucone sygnały
- `trading_trades_total` - Wszystkie transakcje
- `trading_positions_opened_total` - Otwarte pozycje
- `trading_positions_closed_total` - Zamknięte pozycje
- `trading_errors_total` - Błędy

#### Gauges (mogą rosnąć i maleć)
- `trading_open_positions_count` - Liczba otwartych pozycji
- `trading_account_balance` - Saldo konta
- `trading_daily_pnl` - Dzienny P&L
- `trading_unrealized_pnl` - Niezrealizowany P&L
- `trading_win_rate` - Win rate
- `trading_bot_uptime_seconds` - Czas działania bota
- `trading_connection_status` - Status połączeń

#### Histograms (dystrybucje)
- `trading_trade_pnl` - Rozkład P&L
- `trading_trade_duration_seconds` - Czas trwania transakcji
- `trading_api_latency_seconds` - Opóźnienie API

### Przykład Użycia z Grafana

1. Zainstaluj Prometheus:
```bash
docker run -d -p 9090:9090 \
  -v $(pwd)/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus
```

2. Konfiguracja `prometheus.yml`:
```yaml
scrape_configs:
  - job_name: 'trading_bot'
    static_configs:
      - targets: ['localhost:8000']
    scrape_interval: 10s
```

3. Zainstaluj Grafana:
```bash
docker run -d -p 3000:3000 grafana/grafana
```

4. Dodaj Prometheus jako data source w Grafana
5. Importuj dashboard lub stwórz własny

---

## 🏥 Health Checks

### Sprawdź Zdrowie Bota

```python
from bot.monitoring.health import HealthCheck

health = HealthCheck()
status = await health.check_all(
    exchange_client=exchange,
    database_manager=db,
    notification_manager=notifier
)

if status['healthy']:
    print("✅ All systems operational")
else:
    print(f"⚠️ Issues: {health.get_unhealthy_components()}")
```

### Sprawdzane Komponenty

- **Exchange** - Połączenie z Binance
- **Database** - Połączenie z PostgreSQL
- **Telegram** - Połączenie z Telegram Bot API
- **System** - CPU, Memory, Disk usage

---

## 🧪 Enhanced Backtesting

### Walk-Forward Analysis

Testuje strategię na rolling windows (train + test):

```python
from bot.backtesting.enhanced_backtest import EnhancedBacktest

backtest = EnhancedBacktest(initial_capital=10000)

results = backtest.walk_forward_analysis(
    strategy=my_strategy,
    data=historical_data,
    train_period_days=180,  # 6 miesięcy treningu
    test_period_days=30,     # 1 miesiąc testowania
    step_days=30             # Przesuwaj okno co 30 dni
)

print(f"Average Return: {results['average_return_pct']:.2f}%")
print(f"Average Sharpe: {results['average_sharpe']:.2f}")
print(f"Consistency: {results['consistent_profit']:.1%}")
```

### Monte Carlo Simulation

Symuluje różne scenariusze rynkowe:

```python
# Po backtestingu
metrics, trades, equity = backtest.run_backtest(strategy, data)

# Monte Carlo
mc_results = backtest.monte_carlo_simulation(
    trades=trades,
    num_simulations=1000,
    confidence_level=0.95
)

print(f"Expected Return: {mc_results['expected_return_pct']:.2f}%")
print(f"95% Confidence Interval: [{mc_results['confidence_interval']['lower']:.2f}%, "
      f"{mc_results['confidence_interval']['upper']:.2f}%]")
print(f"Probability of Profit: {mc_results['probability_of_profit']:.1%}")
print(f"Worst Case: {mc_results['worst_case_return_pct']:.2f}%")
```

### Comprehensive Metrics

```python
BacktestMetrics:
    # Podstawowe
    - initial_capital: float
    - final_capital: float
    - total_return: float
    - total_return_pct: float
    
    # Statystyki transakcji
    - total_trades: int
    - winning_trades: int
    - losing_trades: int
    - win_rate: float
    
    # P&L
    - gross_profit: float
    - gross_loss: float
    - profit_factor: float
    - average_win: float
    - average_loss: float
    
    # Ryzyko
    - max_drawdown: float
    - max_drawdown_pct: float
    - sharpe_ratio: float
    - sortino_ratio: float
    - calmar_ratio: float
    
    # Czas
    - total_days: int
    - average_holding_period_hours: float
    
    # Inne
    - expectancy: float
    - risk_reward_ratio: float
```

---

## 🔄 Database Operations

### Przykłady Użycia

```python
from bot.storage.database import DatabaseManager
from bot.storage.models import SignalType, TradeStatus

db = DatabaseManager()

# Zapisz sygnał
signal = db.save_signal({
    'strategy_name': 'TrendFollowing',
    'symbol': 'BTCUSDT',
    'signal_type': SignalType.BUY,
    'entry_price': 111500.00,
    'stop_loss': 110000.00,
    'take_profit': 114000.00,
    'position_size': 0.001,
    'confidence': 0.85,
    'reason': 'EMA crossover confirmed'
})

# Oznacz jako wykonany
db.mark_signal_executed(signal.id)

# Zapisz transakcję
trade = db.save_trade({
    'signal_id': signal.id,
    'order_id': 'BIN123456',
    'symbol': 'BTCUSDT',
    'side': 'BUY',
    'status': TradeStatus.FILLED,
    'quantity': 0.001,
    'price': 111500.00
})

# Zapisz pozycję
position = db.save_position({
    'position_id': 'POS_001',
    'symbol': 'BTCUSDT',
    'side': 'LONG',
    'entry_trade_id': trade.id,
    'entry_price': 111500.00,
    'entry_timestamp': datetime.utcnow(),
    'quantity': 0.001,
    'strategy_name': 'TrendFollowing'
})

# Zamknij pozycję
db.close_position(
    position_id='POS_001',
    exit_trade_id=exit_trade.id,
    exit_price=113000.00,
    realized_pnl=1.50
)

# Pobierz statystyki
stats = db.get_statistics(days=30)
print(f"Win Rate: {stats['win_rate']:.1%}")
print(f"Total P&L: ${stats['total_pnl']:,.2f}")

# Dzienne metryki
daily = db.calculate_daily_metrics()
print(f"Today's Trades: {daily['total_trades']}")
print(f"Today's P&L: ${daily['total_pnl']:+,.2f}")
```

---

## 📊 Viewing Statistics

### Command Line

```bash
# Wszystkie statystyki
python3 -m bot.scripts.view_stats
```

**Wyświetla:**
- Overall statistics (30 dni)
- Recent signals (10 ostatnich)
- Recent positions (10 ostatnich)
- Open positions
- Today's performance
- Recent backtest results

### Programmatically

```python
from bot.storage.database import DatabaseManager

db = DatabaseManager()

# Ogólne statystyki
stats = db.get_statistics(days=7)

# Sygnały
signals = db.get_signals(
    strategy_name='TrendFollowing',
    symbol='BTCUSDT',
    executed=True,
    limit=50
)

# Transakcje
trades = db.get_trades(
    symbol='BTCUSDT',
    status=TradeStatus.FILLED,
    start_date=datetime(2025, 10, 1)
)

# Pozycje
positions = db.get_positions(
    status=PositionStatus.CLOSED,
    strategy_name='TrendFollowing'
)

# Otwarte pozycje
open_positions = db.get_open_positions()

# Wyniki backtestów
backtests = db.get_best_backtest_results(
    strategy_name='TrendFollowing',
    symbol='BTCUSDT',
    metric='sharpe_ratio',
    limit=10
)
```

---

## 🔧 Configuration

### Environment Variables

Dodaj do `.env.demo`:

```bash
# Database (już jest w docker-compose.yml)
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=trading_bot
POSTGRES_USER=trading_bot
POSTGRES_PASSWORD=test_password_123

# Monitoring
METRICS_PORT=8000
HEALTH_CHECK_INTERVAL=60

# Bot
SAVE_TO_DATABASE=true
ENABLE_METRICS=true
ENABLE_HEALTH_CHECKS=true
```

### Docker Setup

PostgreSQL już jest w `docker-compose.yml`:

```yaml
services:
  postgres:
    image: postgres:15-alpine
    container_name: trading-postgres
    environment:
      POSTGRES_DB: trading_bot
      POSTGRES_USER: trading_bot
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres-data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
```

Uruchom:
```bash
docker-compose up -d postgres
```

---

## 📁 File Structure

```
bot/
├── storage/
│   ├── __init__.py
│   ├── models.py           # Database models (SQLAlchemy)
│   └── database.py         # Database manager
├── monitoring/
│   ├── __init__.py
│   ├── metrics.py          # Prometheus metrics
│   └── health.py           # Health checks
├── backtesting/
│   └── enhanced_backtest.py  # Advanced backtesting
└── scripts/
    ├── init_database.py    # Initialize DB
    └── view_stats.py       # View statistics
```

---

## 🎯 Integration with Bot

Bot automatycznie:

1. **Zapisuje sygnały** - gdy strategia generuje sygnał
2. **Zapisuje transakcje** - gdy zlecenie jest wykonane
3. **Zapisuje pozycje** - entry + exit
4. **Aktualizuje metryki** - Prometheus counters/gauges
5. **Wykonuje health checks** - co N sekund
6. **Zapisuje stan** - dla recovery

**Przykład integracji** (już w kodzie):

```python
# W TradingBot
from bot.storage.database import DatabaseManager
from bot.monitoring.metrics import MetricsCollector
from bot.monitoring.health import HealthCheck

class TradingBot:
    def __init__(self):
        self.db = DatabaseManager()
        self.metrics = MetricsCollector(port=8000)
        self.health = HealthCheck()
        
        # Start metrics server
        self.metrics.start_server()
    
    async def execute_signal(self, signal):
        # Zapisz do bazy
        db_signal = self.db.save_signal(signal)
        
        # Zapisz metrykę
        self.metrics.record_signal_generated(
            strategy=signal['strategy'],
            symbol=signal['symbol'],
            signal_type=signal['type']
        )
        
        # Wykonaj zlecenie...
        trade = await self.execute_order(signal)
        
        # Zapisz transakcję
        self.db.save_trade(trade)
        
        # Metryki
        self.metrics.record_trade(
            symbol=trade['symbol'],
            side=trade['side'],
            status=trade['status']
        )
```

---

## 🚨 Troubleshooting

### Database Connection Failed

```bash
# Sprawdź czy PostgreSQL działa
docker-compose ps postgres

# Sprawdź logi
docker-compose logs postgres

# Restart
docker-compose restart postgres
```

### Metrics Not Showing

```bash
# Sprawdź czy port 8000 jest wolny
netstat -tlnp | grep 8000

# Testuj endpoint
curl http://localhost:8000/metrics
```

### Table Already Exists

```python
# Drop i odtwórz (OSTROŻNIE - traci dane!)
db = DatabaseManager()
db.drop_all()
db.init_db()
```

---

## 📚 Next Steps

1. ✅ **Database Persistence** - ZROBIONE
2. ✅ **Prometheus Metrics** - ZROBIONE
3. ✅ **Health Checks** - ZROBIONE
4. ✅ **Enhanced Backtesting** - ZROBIONE
5. ⏳ **Grafana Dashboard** - TODO (importuj z JSON)
6. ⏳ **Automated Reports** - TODO (daily email/telegram)
7. ⏳ **Real-time Alerts** - TODO (na anomalie)

---

**Stworzono:** 2025-10-16  
**Status:** ✅ GOTOWE DO UŻYCIA
