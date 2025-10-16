# 📱 Telegram Notifications Setup

## Czemu Telegram?

Telegram pozwala botowi wysyłać Ci powiadomienia o:
- 📊 Nowych sygnałach tradingowych
- ✅ Wykonanych transakcjach
- ⚠️ Błędach i ostrzeżeniach
- 📈 Dziennych podsumowaniach

## 🚀 Krok po Kroku (5 minut)

### Krok 1: Stwórz Telegram Bota (2 minuty)

1. **Otwórz Telegram** na telefonie lub komputerze

2. **Znajdź BotFather:**
   - Wyszukaj: `@BotFather`
   - To oficjalny bot Telegrama do tworzenia botów

3. **Stwórz nowego bota:**
   - Wyślij: `/newbot`
   - BotFather zapyta o nazwę:
     - Wpisz np: `My BTC Trading Bot`
   - BotFather zapyta o username:
     - Wpisz np: `my_btc_trading_bot` (musi kończyć się na `bot`)

4. **Zapisz token:**
   - BotFather wyśle Ci token, np:
   ```
   123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567890
   ```
   - **WAŻNE:** Zapisz ten token!

### Krok 2: Dodaj Token do .env (30 sekund)

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
nano .env
```

Dodaj linię:
```bash
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567890
```

Zapisz (Ctrl+X, Y, Enter)

### Krok 3: Zdobądź Chat ID (2 minuty)

#### Automatyczny sposób (ŁATWY):

```bash
python3 -m bot.scripts.get_telegram_chat_id
```

Skrypt Cię przeprowadzi przez proces:
1. Otwórz Telegram
2. Znajdź swojego bota (po nazwie użytkownika)
3. Kliknij START
4. Wyślij dowolną wiadomość (np. "Cześć")
5. Wróć do terminala i naciśnij ENTER
6. Skrypt pokaże Twoje Chat ID

#### Ręczny sposób:

1. **Wyślij wiadomość do bota** w Telegram
2. **Otwórz w przeglądarce:**
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
   ```
   Zastąp `<YOUR_BOT_TOKEN>` swoim tokenem

3. **Znajdź Chat ID** w odpowiedzi JSON:
   ```json
   {
     "result": [{
       "message": {
         "chat": {
           "id": 123456789  ← TO JEST TWOJE CHAT ID
         }
       }
     }]
   }
   ```

### Krok 4: Dodaj Chat ID do .env (30 sekund)

```bash
nano .env
```

Dodaj linię:
```bash
TELEGRAM_CHAT_ID=123456789
```

Zapisz (Ctrl+X, Y, Enter)

### Krok 5: Test! (30 sekund)

Automatyczny test:
```bash
python3 -m bot.scripts.get_telegram_chat_id
```

Jeśli masz już Chat ID w .env, skrypt wyśle testową wiadomość!

## 📋 Kompletny przykład .env

```bash
# Binance Testnet
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_SECRET_KEY=your_testnet_secret_key_here
BINANCE_TESTNET=true

# Telegram Notifications
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567890
TELEGRAM_CHAT_ID=123456789

# Trading Config
MAX_POSITION_SIZE=0.001
RISK_PERCENTAGE=0.5
MAX_DAILY_LOSS=2.0

# Other
POSTGRES_PASSWORD=test_password_123
ENVIRONMENT=development
LOG_LEVEL=DEBUG
```

## ✅ Weryfikacja

Po skonfigurowaniu, sprawdź czy działa:

```bash
python3 -m bot.scripts.get_telegram_chat_id
```

Powinieneś otrzymać wiadomość na Telegram!

## 📱 Jakie powiadomienia dostaniesz?

### 1. Sygnały Tradingowe
```
🔔 Trading Signal

Symbol: BTCUSDT
Side: BUY
Entry: $67,234.50
Stop Loss: $66,234.50
Take Profit: $69,234.50

Reason: EMA Crossover
```

### 2. Wykonane Transakcje
```
✅ Order Executed

BUY 0.015 BTC @ $67,234.50
Order ID: 12345678
Status: FILLED
```

### 3. Zamknięte Pozycje
```
💰 Position Closed

BTCUSDT
Entry: $67,234.50
Exit: $68,500.00
P&L: +$189.75 (+1.88%)
```

### 4. Błędy i Ostrzeżenia
```
⚠️ Warning

Insufficient balance
Available: $50.00
Required: $100.00
```

### 5. Dzienne Podsumowanie
```
📊 Daily Summary

Trades: 5
Win Rate: 60%
P&L: +$245.50 (+2.45%)
```

## 🔧 Troubleshooting

### Nie mogę znaleźć BotFather
- Username: `@BotFather`
- Link: https://t.me/botfather

### Bot nie odpowiada
- Sprawdź czy kliknąłeś START
- Wyślij `/start` do bota

### "Unauthorized" error
- Sprawdź czy token jest prawidłowy
- Token powinien być bez spacji
- Format: `123456789:ABCdefGHI...`

### "Chat not found" error
- Upewnij się że wysłałeś wiadomość DO bota
- Chat ID powinno być numerem (np. 123456789)
- Użyj skryptu `get_telegram_chat_id.py`

### Nie dostaje powiadomień
1. Sprawdź .env:
   ```bash
   cat .env | grep TELEGRAM
   ```
2. Powinny być 2 linie:
   - TELEGRAM_BOT_TOKEN
   - TELEGRAM_CHAT_ID
3. Uruchom test:
   ```bash
   python3 -m bot.scripts.get_telegram_chat_id
   ```

## 🎯 Przykładowe Użycie

Po skonfigurowaniu, bot automatycznie wyśle powiadomienia gdy:

```bash
# Paper trading
python3 -m bot.scripts.paper_trade --duration 10

# Live trading (testnet)
python3 -m bot.main
```

Zobaczysz wszystkie sygnały i transakcje na Telegram!

## ⚙️ Konfiguracja Powiadomień

W przyszłości możesz skonfigurować:
- Poziomy priorytetów (critical, warning, info)
- Filtry (tylko ważne powiadomienia)
- Cichy tryb (nocny)
- Grupy (wysyłaj do grupy zamiast prywatnej wiadomości)

## 🔒 Bezpieczeństwo

⚠️ **NIGDY nie udostępniaj:**
- Bot Token
- Chat ID
- API Keys

💡 **Trzymaj je bezpiecznie w .env**

## 📞 Pomoc

Jeśli masz problem:
1. Sprawdź czy wysłałeś wiadomość do bota
2. Użyj skryptu: `python3 -m bot.scripts.get_telegram_chat_id`
3. Sprawdź .env czy token i chat ID są poprawne
4. Sprawdź logi: `tail -f logs/trading_bot.log`

---

**Gotowe!** Teraz Twój bot może wysyłać Ci powiadomienia! 🎉
