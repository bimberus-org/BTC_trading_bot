# 🚀 Szybki Start - BTC Trading Bot

## ✅ Status Projektu

**Ostatnia aktualizacja:** 2025-10-16

### Skonfigurowane
- ✅ Binance Demo API (demo.binance.com)
- ✅ Telegram Bot (token + chat ID)
- ✅ Python environment (venv)
- ✅ Wszystkie zależności zainstalowane
- ✅ Połączenie z Binance testowane i działa

### Dostępne środki na testnecie
```
BTC:  0.01 BTC
USDT: 5,000 USDT
USDC: 5,000 USDC
```

---

## 📋 Konfiguracja

### 1. Pliki konfiguracyjne

Projekt używa `.env.demo` (już skonfigurowane):
```bash
# API Keys (demo.binance.com)
BINANCE_API_KEY=p85WC8Kccu...
BINANCE_SECRET_KEY=Y44AyMOq14o9tM...
BINANCE_TESTNET=true
BINANCE_TESTNET_TYPE=demo

# Telegram
TELEGRAM_BOT_TOKEN=8418337113:AAFFJqs...
TELEGRAM_CHAT_ID=5808102275

# Trading Settings (konserwatywne dla testów)
MAX_POSITION_SIZE=0.001      # Max 0.001 BTC per trade
RISK_PERCENTAGE=0.5          # Ryzykuj 0.5% per trade
MAX_DAILY_LOSS=2.0           # Stop przy 2% dziennej straty
STOP_LOSS_PERCENTAGE=2.0
TAKE_PROFIT_PERCENTAGE=4.0
```

---

## 🏃 Uruchamianie

### Aktywacja środowiska
```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
source venv/bin/activate
```

### 1. Test połączenia
```bash
python -m bot.scripts.test_connection
```

**Oczekiwany output:**
```
✅ Connected successfully!
💰 Account Balance:
  BTC: 0.01000000
  USDT: 5000.00000000
📊 Current Market Prices:
  BTCUSDT: $111,655.50
✅ Ready to trade!
```

### 2. Test Telegram Chat ID
```bash
python -m bot.scripts.get_telegram_chat_id
```

### 3. Backtesting strategii
```bash
# Test trend following strategy
python -m bot.scripts.run_backtest \
    --strategy trendfollowing \
    --symbol BTCUSDT \
    --interval 5m \
    --start-date 2024-12-01 \
    --end-date 2024-12-31 \
    --show-trades
```

### 4. Paper Trading (symulacja)
```bash
# Uruchom bota w trybie paper trading (nie wykonuje prawdziwych transakcji)
python -m bot.scripts.paper_trade \
    --strategy trendfollowing \
    --symbol BTCUSDT \
    --interval 5m
```

### 5. Live Trading (OSTROŻNIE!)
```bash
# Uruchom prawdziwy bot
python -m bot.main
```

**⚠️ UWAGA:** Nawet na testnecie, zawsze najpierw przetestuj w paper trading!

---

## 🎯 Dostępne Strategie

### 1. Trend Following (`trendfollowing`)
- EMA Crossover (9/21)
- RSI confirmation
- ATR-based stop loss
- Best for: Strong trending markets

### 2. Mean Reversion (`meanreversion`)
- Bollinger Bands
- RSI overbought/oversold
- Best for: Ranging/sideways markets

### 3. Grid Trading (`gridtrading`)
- Multiple grid levels
- Profits from oscillations
- Best for: Choppy markets with no clear trend

### 4. ML Strategy (`mlstrategy`)
- LSTM price predictions
- Technical indicator confirmation
- Best for: When you have trained ML model

---

## 📊 Monitorowanie

### API Dashboard
```bash
# W osobnym terminalu
uvicorn bot.api.server:app --host 0.0.0.0 --port 8000
```

Następnie otwórz: http://localhost:8000/docs

### Dostępne endpointy:
- `GET /status` - Status bota
- `GET /balance` - Saldo konta
- `GET /positions` - Otwarte pozycje
- `POST /start` - Start trading
- `POST /stop` - Stop trading

### Logi
```bash
# Live logs
tail -f logs/trading_bot.log

# Tylko błędy
tail -f logs/errors.log
```

---

## 🧪 Testowanie

### Uruchom testy jednostkowe
```bash
pytest tests/ -v
```

### Testy z coverage
```bash
pytest --cov=bot tests/
```

---

## 🔧 Typowe Problemy

### Problem: ModuleNotFoundError
**Rozwiązanie:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Problem: Brak połączenia z Binance
**Sprawdź:**
1. Czy API keys są poprawne w `.env.demo`
2. Czy `BINANCE_TESTNET=true`
3. Czy `BINANCE_TESTNET_TYPE=demo`

**Test:**
```bash
python -m bot.scripts.test_connection
```

### Problem: Telegram nie wysyła wiadomości
**Sprawdź:**
1. Bot token w `.env.demo`
2. Chat ID w `.env.demo`

**Pobierz chat ID:**
```bash
python -m bot.scripts.get_telegram_chat_id
```

---

## 📚 Przydatne Komendy

### Zobacz strukturę projektu
```bash
tree -L 2 -I 'venv|__pycache__|*.pyc'
```

### Sprawdź logi z ostatniej godziny
```bash
tail -n 1000 logs/trading_bot.log | grep "$(date +%Y-%m-%d)"
```

### Sprawdź aktywne strategie
```bash
ls -la bot/strategies/*.py
```

### Quick test wszystkich komponentów
```bash
./quick_test.sh
```

---

## 🎓 Kolejne Kroki

### Dla początkujących:
1. ✅ Przeczytaj `README.md` - pełna dokumentacja
2. ✅ Przetestuj `test_connection` - sprawdź, czy wszystko działa
3. ✅ Uruchom backtest - zobacz jak działa strategia
4. ✅ Spróbuj paper trading - testuj bez ryzyka
5. ⏳ Modyfikuj parametry strategii
6. ⏳ Twórz własne strategie

### Dla zaawansowanych:
1. Zobacz `ANALIZA_I_PLAN.md` - roadmap rozwoju
2. Eksperymentuj z ML models
3. Dodaj nowe strategie
4. Rozbuduj backtesting
5. Integruj z innymi giełdami

---

## 📞 Pomoc

### Dokumentacja
- `README.md` - pełna dokumentacja projektu
- `FEATURES.md` - lista funkcjonalności
- `USAGE.md` - szczegółowe instrukcje użytkowania
- `ANALIZA_I_PLAN.md` - analiza i plan rozwoju
- `TESTING.md` - guide po testowaniu

### Przydatne linki
- Binance Demo: https://demo.binance.com/
- Binance Testnet API Docs: https://testnet.binancefuture.com/
- Telegram Bot API: https://core.telegram.org/bots/api

---

## ⚠️ Ostrzeżenia

1. **To jest bot tradingowy** - może tracić pieniądze
2. **Zawsze testuj na papierze** przed live trading
3. **Nigdy nie inwestuj więcej** niż możesz stracić
4. **Monitor regularnie** - bot nie jest w 100% autonomiczny
5. **Zachowaj ostrożność** - crypto jest volatile

---

**Happy Trading! 🚀💰**
