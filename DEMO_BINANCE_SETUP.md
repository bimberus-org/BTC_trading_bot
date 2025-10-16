# 🚀 Binance Demo Setup - Kompletny Przewodnik (ZALECANE!)

## ⚡ Dlaczego demo.binance.com?

**demo.binance.com** to NOWY i LEPSZY testnet od Binance:
- ✅ Najbliższy prawdziwemu Binance
- ✅ Więcej funkcji (Spot, Futures, Options)
- ✅ Lepszy UX i interfejs
- ✅ Aktywnie wspierany przez Binance
- ✅ Testowe środki bez limitu
- ⚡ **ZALECANY dla nowych projektów!**

**testnet.binance.vision** to stary testnet (legacy):
- ⚠️ Mniej funkcji
- ⚠️ Rzadziej aktualizowany
- ⚠️ Może być wyłączony w przyszłości

---

## 📋 Co już działa:
- ✅ Telegram Bot - w pełni funkcjonalny
- ✅ Telegram Chat ID - skonfigurowany
- ✅ Wsparcie dla demo.binance.com - DODANE!
- ⚠️ Binance Demo API Keys - wymagają wygenerowania

---

## 🔧 Setup - Krok po kroku (5 minut!)

### **KROK 1: Wygeneruj klucze Binance Demo**

#### 1.1. Odwiedź Binance Demo
```
https://demo.binance.com/
```

#### 1.2. Zaloguj się
- **Email:** Możesz użyć dowolnego emaila (nawet fake)
- **Password:** Ustaw hasło
- Nie wymaga weryfikacji email!

#### 1.3. Otrzymaj testowe środki (Faucet)
Po zalogowaniu otrzymasz automatycznie:
- **10 BTC** (testowe)
- **100,000 USDT** (testowe)
- **100 BNB** (testowe)
- **To NIE są prawdziwe pieniądze!**

#### 1.4. Wygeneruj klucze API
1. Przejdź do: https://demo.binance.com/en/my/settings/api-management
2. Kliknij **"Create API"**
3. Wpisz nazwę (np. "Trading Bot")
4. **WAŻNE:** Zaznacz uprawnienia:
   - ✅ **Enable Reading**
   - ✅ **Enable Spot & Margin Trading**
   - ✅ **Enable Futures** (jeśli planujesz futures)
   - ❌ **Enable Withdrawals** (NIE zaznaczaj!)
5. Kliknij **"Create"**

#### 1.5. Zapisz klucze
**WAŻNE:** Zapisz klucze zaraz po utworzeniu!
- **API Key** - długi ciąg znaków (publiczny)
- **Secret Key** - długi ciąg znaków (PRYWATNY, NIE UDOSTĘPNIAJ!)

**Secret Key pokazuje się tylko RAZ!**

---

### **KROK 2: Zaktualizuj .env.demo**

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
nano .env.demo
```

**Wklej swoje klucze:**
```bash
# Binance Demo Testnet Configuration (demo.binance.com)
BINANCE_API_KEY=twoj_demo_api_key
BINANCE_SECRET_KEY=twoj_demo_secret_key
BINANCE_TESTNET=true
BINANCE_TESTNET_TYPE=demo

# Telegram (już skonfigurowany - NIE ZMIENIAJ)
TELEGRAM_BOT_TOKEN=8418337113:AAFFJqsunjk-WPeXJYoDLRLXIiaJ2a5g_zs
TELEGRAM_CHAT_ID=5808102275

# Trading Configuration (Conservative)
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

# Test Binance Demo + Telegram
python3 << 'PYEOF'
import sys
import os
from pathlib import Path

# Load .env.demo
env_path = Path('.env.demo')
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

print("=" * 70)
print("🧪 TEST: Binance Demo + Telegram")
print("=" * 70)

from binance.client import Client
import urllib.request
import urllib.parse
import json

try:
    # Test Binance Demo
    client = Client(
        os.getenv('BINANCE_API_KEY'),
        os.getenv('BINANCE_SECRET_KEY')
    )
    
    # Override to demo
    client.API_URL = 'https://demo-api.binance.com/api'
    
    # Get account info
    account = client.get_account()
    
    # Get BTC price
    ticker = client.get_symbol_ticker(symbol="BTCUSDT")
    btc_price = float(ticker['price'])
    
    # Get balances
    balances = {b['asset']: float(b['free']) for b in account['balances'] if float(b['free']) > 0}
    
    print("\n✅ Binance Demo: Połączony!")
    print(f"   URL: https://demo-api.binance.com")
    print(f"   Cena BTC: ${btc_price:,.2f}")
    print(f"   Aktywne aktywa: {len(balances)}")
    
    print(f"\n💰 Top 5 sald:")
    for asset, amount in list(balances.items())[:5]:
        print(f"   {asset}: {amount:.8f}")
    
    # Send Telegram notification
    print("\n📱 Wysyłam powiadomienie na Telegram...")
    
    url = f"https://api.telegram.org/bot{os.getenv('TELEGRAM_BOT_TOKEN')}/sendMessage"
    
    message = f"""🎉 <b>Binance Demo - Wszystko Działa!</b>

✅ <b>Binance Demo:</b> Połączony
✅ <b>Telegram:</b> Połączony
✅ <b>Konfiguracja:</b> .env.demo

📊 <b>Status:</b>
• Cena BTC: ${btc_price:,.2f}
• Aktywnych aktywów: {len(balances)}
• Testnet: demo.binance.com

🚀 <b>Bot gotowy do uruchomienia!</b>

<b>Następne kroki:</b>
<code>source venv/bin/activate</code>
<code>./quick_test.sh demo</code>"""
    
    data = urllib.parse.urlencode({
        'chat_id': os.getenv('TELEGRAM_CHAT_ID'),
        'text': message,
        'parse_mode': 'HTML'
    }).encode('utf-8')
    
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=10) as response:
        result = json.loads(response.read().decode('utf-8'))
        if result.get('ok'):
            print("✅ Powiadomienie wysłane na Telegram!")
            print("📱 Sprawdź swojego bota w Telegram!")
    
    print("\n" + "=" * 70)
    print("✅ WSZYSTKO DZIAŁA POPRAWNIE!")
    print("=" * 70)
    print("\n🎯 Możesz teraz uruchomić bota:")
    print("   ./quick_test.sh demo")
    
except Exception as e:
    print(f"\n❌ Błąd: {e}")
    print("\n💡 Sprawdź czy:")
    print("   1. Klucze API są poprawne")
    print("   2. Klucze mają uprawnienia 'Enable Reading' i 'Enable Spot Trading'")
    print("   3. Jesteś na demo.binance.com (nie binance.com!)")
    import traceback
    traceback.print_exc()

PYEOF
```

---

## 🎯 Quick Test

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot
source venv/bin/activate

# Test z .env.demo
ENV_FILE=.env.demo python3 -m bot.scripts.paper_trade --duration 5
```

---

## 📊 Porównanie Testnetów

| Feature | demo.binance.com ⚡ | testnet.binance.vision | Mainnet 🔴 |
|---------|---------------------|------------------------|-----------|
| **Status** | ✅ Aktywny, zalecany | ⚠️ Legacy | 🔴 Prawdziwe pieniądze |
| **Spot Trading** | ✅ TAK | ✅ TAK | ✅ TAK |
| **Futures** | ✅ TAK | ✅ TAK | ✅ TAK |
| **Options** | ✅ TAK | ❌ NIE | ✅ TAK |
| **Testowe środki** | ✅ Nielimitowane | ✅ Z faucet | ❌ Prawdziwe $ |
| **Interface** | ✅ Nowy, lepszy | ⚠️ Stary | ✅ Produkcyjny |
| **Rejestracja** | ✅ Email (bez weryfikacji) | ✅ GitHub | ✅ KYC wymagane |
| **Dla testów** | ✅✅✅ NAJLEPSZY | ✅ OK | ❌ NIE! |

---

## ⚙️ Jak używać obu testnetów?

Bot obsługuje OBA testnety. Wybierz przez zmienną `BINANCE_TESTNET_TYPE`:

### **demo.binance.com** (ZALECANE)
```bash
BINANCE_TESTNET=true
BINANCE_TESTNET_TYPE=demo
```

### **testnet.binance.vision** (Legacy)
```bash
BINANCE_TESTNET=true
BINANCE_TESTNET_TYPE=vision
```

---

## 🚀 Następne kroki

Po udanym teście:

```bash
# 1. Paper trading (5 minut)
./quick_test.sh demo

# 2. Backtesting
python3 -m bot.scripts.run_backtest --strategy trendfollowing

# 3. Live bot (z ostrożnością!)
python3 -m bot.scripts.start_bot --config .env.demo
```

---

## ⚠️ Ważne informacje

### Bezpieczeństwo
- ✅ **Demo:** 100% bezpieczny, testowe środki
- ✅ **Testnet Vision:** 100% bezpieczny, testowe środki
- 🔴 **Mainnet:** PRAWDZIWE PIENIĄDZE - używaj tylko po pełnych testach!

### Klucze API
- Klucze z `demo.binance.com` działają tylko na demo
- Klucze z `testnet.binance.vision` działają tylko na vision
- Klucze z `binance.com` działają tylko na mainnet
- **NIE MIESZAJ ICH!**

### Testowe środki
Na demo.binance.com otrzymujesz automatycznie:
- 10 BTC
- 100,000 USDT
- 100 BNB
- Możesz "doładować" w każdej chwili
- To NIE są prawdziwe pieniądze!

---

## 🎓 Tips & Tricks

### 1. Resetowanie konta demo
Jeśli coś pójdzie nie tak, możesz:
- Utworzyć nowe klucze API
- Usunąć stare klucze
- Konto demo nie wygasa!

### 2. Monitorowanie
Możesz sprawdzać swoje transakcje na:
```
https://demo.binance.com/en/my/orders/exchange/openorder
```

### 3. Wielokrotne testy
Możesz mieć wiele par kluczy API:
- Jeden dla bota
- Jeden dla backtestingu
- Jeden dla manual tradingu

---

## ❓ FAQ

**Q: Czy mogę stracić prawdziwe pieniądze?**  
A: **NIE!** Demo używa tylko testowych środków. To symulacja.

**Q: Czy muszę weryfikować email?**  
A: NIE! Demo nie wymaga weryfikacji.

**Q: Czy klucze wygasają?**  
A: Nie, ale możesz je usunąć i utworzyć nowe w każdej chwili.

**Q: Czy mogę używać mainnet?**  
A: TAK, ale TYLKO po pełnych testach na demo! Mainnet = prawdziwe pieniądze.

**Q: Różnice między demo a mainnet?**  
A: Demo jest IDENTYCZNY funkcjonalnie, ale używa testowych środków.

**Q: Czy demo ma opóźnienia?**  
A: Ceny są PRAWDZIWE (live), ale transakcje są symulowane.

---

## 📚 Dodatkowe zasoby

- **Binance Demo:** https://demo.binance.com/
- **API Management:** https://demo.binance.com/en/my/settings/api-management
- **API Docs:** https://binance-docs.github.io/apidocs/spot/en/
- **Telegram Setup:** `cat TELEGRAM_SETUP.md`
- **Testing Guide:** `cat TESTING.md`

---

## 🎯 Podsumowanie

1. ✅ Wygeneruj klucze na demo.binance.com
2. ✅ Zaktualizuj .env.demo
3. ✅ Przetestuj połączenie (skrypt powyżej)
4. ✅ Dostaniesz powiadomienie na Telegram
5. ✅ Uruchom bota: `./quick_test.sh demo`

---

**Powodzenia! 🚀**

Bot wspiera teraz OBA testnety:
- ⚡ **demo.binance.com** (ZALECANY)
- ⚠️ **testnet.binance.vision** (Legacy)
