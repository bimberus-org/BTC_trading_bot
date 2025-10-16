# 🚀 Binance Testnet Setup - Kompletny Przewodnik

## ✅ Co działa obecnie:
- ✅ Telegram Bot - w pełni funkcjonalny
- ✅ Telegram Chat ID - skonfigurowany
- ⚠️ Binance API Keys - wymagają aktualizacji

## 📋 Dlaczego Binance API nie działa?

Błąd: `APIError(code=-2015): Invalid API-key, IP, or permissions for action`

**Możliwe przyczyny:**
1. Klucze API są z Binance.com (a nie testnet)
2. Klucze wygasły
3. Brak odpowiednich uprawnień
4. IP nie jest na whiteliście

---

## 🔧 Jak naprawić - Krok po kroku

### **KROK 1: Zdobądź nowe klucze Binance Testnet**

#### 1.1. Odwiedź Binance Testnet
```
https://testnet.binance.vision/
```

#### 1.2. Zaloguj się przez GitHub
- Kliknij "Login with GitHub"
- Autoryzuj aplikację

#### 1.3. Otrzymaj testowe środki (Faucet)
```
https://testnet.binance.vision/
```
- Po zalogowaniu, przejdź do sekcji "Faucet"
- Otrzymasz testowe BTC, USDT, BNB
- **To NIE są prawdziwe pieniądze!**

#### 1.4. Wygeneruj klucze API
```
https://testnet.binance.vision/
```
- Przejdź do "API Keys"
- Kliknij "Create API Key"
- **WAŻNE:** Zaznacz uprawnienia:
  - ✅ Enable Reading
  - ✅ Enable Spot & Margin Trading
  - ❌ Enable Withdrawals (NIE zaznaczaj!)
  - ❌ Enable Futures (opcjonalnie)

#### 1.5. Zapisz klucze
**WAŻNE:** Zapisz klucze zaraz po utworzeniu!
- **API Key** - długi ciąg znaków (publiczny)
- **Secret Key** - długi ciąg znaków (PRYWATNY, NIE UDOSTĘPNIAJ!)

---

### **KROK 2: Zaktualizuj .env.testnet**

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
nano .env.testnet
```

**Zaktualizuj te linie:**
```bash
# Binance Testnet (NOWE KLUCZE!)
BINANCE_API_KEY=twoj_nowy_api_key_z_testnet
BINANCE_SECRET_KEY=twoj_nowy_secret_key_z_testnet
BINANCE_TESTNET=true

# Telegram (to już działa - NIE ZMIENIAJ)
TELEGRAM_BOT_TOKEN=8418337113:AAED...
TELEGRAM_CHAT_ID=5808102275

# Trading Configuration
MAX_POSITION_SIZE=0.001
RISK_PERCENTAGE=0.5
MAX_DAILY_LOSS=2.0
STOP_LOSS_PERCENTAGE=2.0
TAKE_PROFIT_PERCENTAGE=4.0

# Application
ENVIRONMENT=development
LOG_LEVEL=DEBUG
POSTGRES_PASSWORD=test_password_123
```

**Zapisz:** Ctrl+X, potem Y, potem Enter

---

### **KROK 3: Przetestuj połączenie**

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
source venv/bin/activate

# Test Binance Testnet
python3 -c "
from binance.client import Client
import os
from pathlib import Path

# Load .env.testnet
with open('.env.testnet') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            os.environ[key.strip()] = value.strip()

try:
    client = Client(
        os.getenv('BINANCE_API_KEY'),
        os.getenv('BINANCE_SECRET_KEY'),
        testnet=True
    )
    
    account = client.get_account()
    print('✅ Binance Testnet: Połączony!')
    
    balances = {b['asset']: float(b['free']) for b in account['balances'] if float(b['free']) > 0}
    print(f'💰 Aktywne aktywa: {len(balances)}')
    
    for asset, amount in list(balances.items())[:5]:
        print(f'   {asset}: {amount:.8f}')
    
    ticker = client.get_symbol_ticker(symbol='BTCUSDT')
    print(f\"📊 Cena BTC: \${float(ticker['price']):,.2f}\")
    
except Exception as e:
    print(f'❌ Błąd: {e}')
    print('⚠️  Upewnij się że klucze są z testnet.binance.vision!')
"
```

---

## 🎯 Pełny test (Binance + Telegram)

Po aktualizacji kluczy, uruchom:

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
source venv/bin/activate

# Pełny test
python3 << 'PYEOF'
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))

import os
from binance.client import Client
import urllib.request
import urllib.parse
import json

# Load .env.testnet
with open('.env.testnet') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            os.environ[key.strip()] = value.strip()

print("=" * 60)
print("🧪 TEST POŁĄCZEŃ")
print("=" * 60)

# Test Binance
try:
    client = Client(
        os.getenv('BINANCE_API_KEY'),
        os.getenv('BINANCE_SECRET_KEY'),
        testnet=True
    )
    
    account = client.get_account()
    ticker = client.get_symbol_ticker(symbol='BTCUSDT')
    btc_price = float(ticker['price'])
    
    balances = {b['asset']: float(b['free']) for b in account['balances'] if float(b['free']) > 0}
    
    print("\n✅ Binance Testnet: OK")
    print(f"   Cena BTC: ${btc_price:,.2f}")
    print(f"   Aktywne aktywa: {len(balances)}")
    
    # Test Telegram
    url = f"https://api.telegram.org/bot{os.getenv('TELEGRAM_BOT_TOKEN')}/sendMessage"
    
    message = f"""🎉 <b>Wszystkie testy zakończone sukcesem!</b>

✅ <b>Binance Testnet:</b> Połączony
✅ <b>Telegram:</b> Połączony

📊 <b>Status:</b>
• Cena BTC: ${btc_price:,.2f}
• Aktywnych aktywów: {len(balances)}

🚀 <b>Bot gotowy do uruchomienia!</b>

<b>Następne kroki:</b>
1. <code>./quick_test.sh</code>
2. <code>python3 -m bot.scripts.paper_trade --duration 5</code>"""
    
    data = urllib.parse.urlencode({
        'chat_id': os.getenv('TELEGRAM_CHAT_ID'),
        'text': message,
        'parse_mode': 'HTML'
    }).encode('utf-8')
    
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=10) as response:
        result = json.loads(response.read().decode('utf-8'))
        if result.get('ok'):
            print("✅ Telegram: OK")
            print("   Powiadomienie wysłane!")
    
    print("\n" + "=" * 60)
    print("✅ WSZYSTKO DZIAŁA!")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ Błąd: {e}")

PYEOF
```

---

## 📱 Co już działa:

```bash
# Test Telegram (działa!)
python3 -m bot.scripts.get_telegram_chat_id
```

**Wynik:**
```
✅ Loading config from .env.testnet
✅ Bot Token found: 8418337113...5g_zs
✅ Test message sent! Check your Telegram!
```

---

## ⚠️ Ważne uwagi

### Binance Testnet vs Mainnet
- **Testnet** (`testnet.binance.vision`) - testowe środki, bez ryzyka
- **Mainnet** (`binance.com`) - prawdziwe pieniądze, WYSOKIE RYZYKO

### Bezpieczeństwo
- ✅ **Testnet:** Bezpieczny, testowe środki
- ❌ **Mainnet:** Nie używaj dopóki nie przetestujesz wszystkiego!

### Klucze API
- Klucze z `testnet.binance.vision` działają tylko na testnet
- Klucze z `binance.com` działają tylko na mainnet
- **NIE MIESZAJ ICH!**

---

## 🚀 Quick Start

```bash
# 1. Aktualizuj klucze w .env.testnet
nano .env.testnet

# 2. Aktywuj venv
source venv/bin/activate

# 3. Przetestuj połączenie
./quick_test.sh

# 4. Uruchom paper trading (5 minut)
python3 -m bot.scripts.paper_trade --duration 5

# 5. Zobacz backtesting
python3 -m bot.scripts.run_backtest --strategy trendfollowing
```

---

## 📚 Więcej informacji

- **Binance Testnet:** https://testnet.binance.vision/
- **Dokumentacja API:** https://binance-docs.github.io/apidocs/testnet/en/
- **Telegram Setup:** `cat TELEGRAM_SETUP.md`
- **Testing Guide:** `cat TESTING.md`

---

## ❓ FAQ

**Q: Czy mogę stracić prawdziwe pieniądze?**  
A: NIE! Testnet używa tylko testowych środków.

**Q: Skąd wziąć testowe środki?**  
A: Z faucet na https://testnet.binance.vision/

**Q: Klucze wygasają?**  
A: Nie, ale możesz je usunąć i utworzyć nowe.

**Q: Mogę używać mainnet?**  
A: TAK, ale najpierw przetestuj wszystko na testnet!

---

**Powodzenia! 🚀**
