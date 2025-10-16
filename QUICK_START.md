# 🚀 Quick Start - 5 minut do pierwszego testu!

## ✅ Co już masz:
- ✅ Telegram Bot - skonfigurowany i działający
- ✅ Python environment - gotowy
- ✅ Bot code - zaktualizowany z wsparciem dla demo.binance.com

## 🎯 Co musisz zrobić (5 minut):

### KROK 1: Wygeneruj klucze Binance Demo (2 minuty)

1. Odwiedź: **https://demo.binance.com/**
2. Zaloguj się (email + hasło, bez weryfikacji!)
3. Otrzymasz automatycznie:
   - 10 BTC (testowe)
   - 100,000 USDT (testowe)
   - 100 BNB (testowe)
4. Przejdź do: **https://demo.binance.com/en/my/settings/api-management**
5. Kliknij **"Create API"**
6. Wpisz nazwę (np. "Trading Bot")
7. Zaznacz uprawnienia:
   - ✅ Enable Reading
   - ✅ Enable Spot & Margin Trading
8. **ZAPISZ OBA KLUCZE!** (API Key + Secret Key)
   - Secret Key pokazuje się tylko RAZ!

---

### KROK 2: Zaktualizuj konfigurację (1 minuta)

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
nano .env.demo
```

**Zmień te dwie linie na swoje klucze:**
```bash
BINANCE_API_KEY=twoj_demo_api_key_tutaj
BINANCE_SECRET_KEY=twoj_demo_secret_key_tutaj
```

**Zapisz:** Ctrl+X, Y, Enter

---

### KROK 3: Uruchom test (2 minuty)

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
source venv/bin/activate
./quick_test.sh demo
```

**Co się stanie:**
- ✅ Bot połączy się z demo.binance.com
- ✅ Pobierze cenę BTC i Twoje salda
- ✅ Wyśle powiadomienie na Telegram 📱
- ✅ Pokaże że wszystko działa!

---

## 🎉 Gotowe! Co dalej?

### 1. Paper Trading (test na 5 minut)
```bash
source venv/bin/activate
ENV_FILE=.env.demo python3 -m bot.scripts.paper_trade --duration 5
```

Bot będzie:
- Pobierać dane rynkowe
- Analizować sygnały
- Symulować transakcje
- Wysyłać raporty na Telegram

### 2. Backtesting (test strategii)
```bash
python3 -m bot.scripts.run_backtest --strategy trendfollowing
```

### 3. Live Bot (działa 24/7)
```bash
ENV_FILE=.env.demo python3 -m bot.main
```

---

## 📚 Przydatne komendy

```bash
# Test połączenia
./quick_test.sh demo

# Paper trading (5 min)
ENV_FILE=.env.demo python3 -m bot.scripts.paper_trade --duration 5

# Backtest (strategia trend following)
python3 -m bot.scripts.run_backtest --strategy trendfollowing

# Live bot
ENV_FILE=.env.demo python3 -m bot.main

# Zobacz logi
tail -f logs/trading_bot.log

# Sprawdź Telegram Chat ID
python3 -m bot.scripts.get_telegram_chat_id
```

---

## 💡 Tips

### Przełączanie między testnetami:
```bash
# Demo (ZALECANE)
./quick_test.sh demo

# Legacy testnet
./quick_test.sh vision

# Mainnet (OSTROŻNIE!)
./quick_test.sh mainnet
```

### Monitoring:
- **Telegram:** Wszystkie powiadomienia automatyczne
- **Web UI:** https://demo.binance.com/en/my/orders
- **Logs:** `tail -f logs/trading_bot.log`

---

## 🆘 Jeśli coś nie działa

### Błąd: "Invalid API-key"
→ Sprawdź czy klucze są z **demo.binance.com** (nie z binance.com!)
→ Sprawdź czy zaznaczyłeś uprawnienia "Enable Reading" i "Enable Spot Trading"

### Błąd: "Module not found"
→ Aktywuj venv: `source venv/bin/activate`
→ Zainstaluj pakiety: `pip install -r requirements.txt`

### Nie dostajesz powiadomień Telegram
→ Telegram już działa! Sprawdź czy bot nie jest zablokowany w Telegram
→ Wyślij wiadomość do bota: `/start`

---

## 📚 Pełna Dokumentacja

```bash
# Szczegóły demo.binance.com
cat DEMO_BINANCE_SETUP.md

# Porównanie testnetów
cat TESTNET_OPTIONS.md

# Setup Telegram
cat TELEGRAM_SETUP.md

# Przewodnik testowania
cat TESTING.md

# Funkcje bota
cat FEATURES.md
```

---

## 🎯 Podsumowanie

1. ✅ Wygeneruj klucze: https://demo.binance.com/en/my/settings/api-management
2. ✅ Zaktualizuj .env.demo
3. ✅ Uruchom: `./quick_test.sh demo`
4. ✅ Dostaniesz powiadomienie na Telegram!

**To wszystko! Bot gotowy do testowania! 🚀**

Masz już:
- ✅ Telegram: DZIAŁA
- ✅ Konfiguracja: GOTOWA
- ⚡ Binance Demo: CZEKA NA TWOJE KLUCZE

**Zajmie to 5 minut! Start!** 🏁
