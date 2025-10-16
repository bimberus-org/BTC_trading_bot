# 🎯 Binance Testnet Options - Który wybrać?

Bot wspiera **3 opcje** konfiguracji Binance:

## 1. ⚡ demo.binance.com (ZALECANE!)

**Najlepszy wybór dla większości użytkowników!**

### ✅ Zalety:
- Najbliższy prawdziwemu Binance
- Nowy, nowoczesny interfejs
- Spot + Futures + Options
- Nielimitowane testowe środki (10 BTC, 100k USDT)
- Aktywnie wspierany przez Binance
- Szybka rejestracja (email, bez weryfikacji)
- API identyczne jak mainnet

### ⚠️ Wady:
- Wymaga rejestracji (ale bez KYC)

### 📋 Setup:
```bash
# 1. Wygeneruj klucze
https://demo.binance.com/en/my/settings/api-management

# 2. Zaktualizuj .env.demo
nano .env.demo

# 3. Uruchom test
./quick_test.sh demo
```

### 📚 Dokumentacja:
```bash
cat DEMO_BINANCE_SETUP.md
```

---

## 2. ⚠️ testnet.binance.vision (Legacy)

**Stary testnet, nadal działa ale NIE zalecany dla nowych projektów**

### ✅ Zalety:
- Działa bez rejestracji (login przez GitHub)
- Stabilny
- Darmowe testowe środki z faucet

### ⚠️ Wady:
- Stary interfejs
- Mniej funkcji niż demo
- Może zostać wyłączony w przyszłości
- Rzadziej aktualizowany

### 📋 Setup:
```bash
# 1. Wygeneruj klucze
https://testnet.binance.vision/

# 2. Zaktualizuj .env.testnet
nano .env.testnet

# 3. Uruchom test
./quick_test.sh vision
```

### 📚 Dokumentacja:
```bash
cat BINANCE_TESTNET_SETUP.md
```

---

## 3. 🔴 Mainnet (Binance.com) - PRAWDZIWE PIENIĄDZE!

**⚠️ UWAGA: To NIE jest testnet! Używaj TYLKO po pełnych testach!**

### ✅ Kiedy używać:
- Po pełnym przetestowaniu na demo/testnet
- Gdy jesteś pewien strategii
- Gdy masz doświadczenie w tradingu
- Gdy rozumiesz ryzyko

### 🔴 Ryzyko:
- **PRAWDZIWE PIENIĄDZE**
- **MOŻLIWOŚĆ STRATY**
- **BRAK MOŻLIWOŚCI COFNIĘCIA TRANSAKCJI**

### 📋 Setup:
```bash
# 1. Wygeneruj klucze (KYC wymagane!)
https://www.binance.com/en/my/settings/api-management

# 2. Zaktualizuj .env.mainnet
nano .env.mainnet
# BINANCE_TESTNET=false

# 3. PRZETESTUJ DOKŁADNIE!
# Zacznij od małych kwot!
```

---

## 📊 Porównanie

| Feature | demo.binance.com ⚡ | testnet.binance.vision ⚠️ | Mainnet 🔴 |
|---------|---------------------|---------------------------|-----------|
| **Rekomendacja** | ✅✅✅ NAJLEPSZY | ⚠️ OK (legacy) | 🔴 PO TESTACH |
| **Bezpieczeństwo** | ✅ 100% bezpieczny | ✅ 100% bezpieczny | 🔴 Prawdziwe $ |
| **Spot Trading** | ✅ TAK | ✅ TAK | ✅ TAK |
| **Futures** | ✅ TAK | ✅ TAK | ✅ TAK |
| **Options** | ✅ TAK | ❌ NIE | ✅ TAK |
| **Interface** | ✅ Nowy, lepszy | ⚠️ Stary | ✅ Produkcyjny |
| **Testowe środki** | ✅ 10 BTC, 100k USDT | ✅ Z faucet | ❌ Prawdziwe |
| **Rejestracja** | Email (bez KYC) | GitHub login | KYC wymagane |
| **API Docs** | ✅ Aktualne | ⚠️ Stare | ✅ Pełne |
| **Wsparcie** | ✅ Aktywne | ⚠️ Minimalne | ✅ Pełne |
| **Dla nauki** | ✅✅✅ | ✅✅ | ❌ |
| **Dla testów** | ✅✅✅ | ✅✅ | ⚠️ Małe kwoty |
| **Production** | ❌ | ❌ | ✅ |

---

## 🎯 Rekomendacje

### 👨‍💻 Jeśli dopiero zaczynasz:
→ **Użyj demo.binance.com**

### 🔬 Jeśli testujesz strategię:
→ **Użyj demo.binance.com**

### 📚 Jeśli uczysz się API:
→ **Użyj demo.binance.com**

### ⚙️ Jeśli masz stary kod używający testnet.binance.vision:
→ **Rozważ migrację na demo.binance.com**
→ Ale testnet.binance.vision nadal działa!

### 💰 Jeśli chcesz używać prawdziwych pieniędzy:
→ **NAJPIERW przetestuj minimum 2 tygodnie na demo!**
→ **Zacznij od małych kwot (10-100 USDT)**
→ **Monitoruj przez pierwsze 24h non-stop**
→ **Ustaw stop-loss na koncie**

---

## 🔧 Jak przełączać się między testnetami?

### Metoda 1: Używanie różnych plików .env

```bash
# Demo (RECOMMENDED)
./quick_test.sh demo
ENV_FILE=.env.demo python3 -m bot.main

# Testnet Vision
./quick_test.sh vision
ENV_FILE=.env.testnet python3 -m bot.main

# Mainnet (CAREFUL!)
./quick_test.sh mainnet
ENV_FILE=.env.mainnet python3 -m bot.main
```

### Metoda 2: Edycja .env

```bash
# W pliku .env
BINANCE_TESTNET=true
BINANCE_TESTNET_TYPE=demo    # lub 'vision'

# Dla mainnet
BINANCE_TESTNET=false
```

---

## ⚡ Quick Start Guide

### Dla demo.binance.com (5 minut):

```bash
# 1. Wygeneruj klucze
# Odwiedź: https://demo.binance.com/en/my/settings/api-management
# Zapisz: API Key + Secret Key

# 2. Edytuj konfigurację
nano .env.demo
# Wklej swoje klucze

# 3. Test
cd /home/bimbek/GitHubRepos/BTC_trading_bot
source venv/bin/activate
./quick_test.sh demo

# 4. Dostaniesz powiadomienie na Telegram! 📱
```

---

## 📚 Dokumentacja

- **Demo Setup (RECOMMENDED):** `cat DEMO_BINANCE_SETUP.md`
- **Testnet Vision Setup:** `cat BINANCE_TESTNET_SETUP.md`
- **Telegram Setup:** `cat TELEGRAM_SETUP.md`
- **Testing Guide:** `cat TESTING.md`
- **Full Guide:** `cat README.md`

---

## 💡 FAQ

**Q: Który testnet wybrać?**  
A: **demo.binance.com** - to najnowszy i najlepszy!

**Q: Czy mogę używać obu testnetów jednocześnie?**  
A: TAK! Wystarczy przełączać się między `.env.demo` i `.env.testnet`

**Q: Czy klucze są kompatybilne między testnetami?**  
A: NIE! Każdy testnet wymaga własnych kluczy API.

**Q: Czy mogę przetestować strategię na starych danych?**  
A: TAK! Użyj backtestingu: `python3 -m bot.scripts.run_backtest`

**Q: Kiedy przejść na mainnet?**  
A: Dopiero po:
- Minimum 2 tygodniach testów na demo
- Pozytywnymi wynikami backtestu
- Zrozumieniu wszystkich funkcji bota
- Akceptacji ryzyka

**Q: Czy bot może działać na wielu testnetach jednocześnie?**  
A: Nie jednocześnie, ale można łatwo przełączać się między nimi.

---

## 🎯 Podsumowanie

1. **Nauka & Testy:** demo.binance.com ⚡
2. **Legacy projekty:** testnet.binance.vision ⚠️
3. **Produkcja:** binance.com 🔴 (po testach!)

**Wszystko skonfigurowane! Wybierz swój testnet i zacznij! 🚀**

```bash
# Fastest start:
./quick_test.sh demo
```

---

**Bot wspiera wszystkie 3 opcje out-of-the-box!** 🎉
