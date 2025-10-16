# 🚂 Railway Deployment - Step by Step Guide

**Deploy trading bota w chmurze za 5 minut!** ⚡

---

## ✅ **Wymagania:**

- Node.js (do Railway CLI)
- Git
- GitHub account
- Railway account (darmowy: https://railway.app)

---

## 🚀 **Method 1: Deploy via CLI (5 minut)**

### **Step 1: Install Railway CLI**

```bash
npm install -g @railway/cli
```

### **Step 2: Login**

```bash
railway login
# Otworzy się przeglądarka - zaloguj się przez GitHub
```

### **Step 3: Przygotuj projekt**

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot

# Sprawdź czy masz .env (NIE commituj do git!)
ls -la .env*

# Dodaj .dockerignore jeśli nie ma
cat > .dockerignore << 'EOF'
__pycache__/
*.py[cod]
venv/
.env
.env.*
.git/
.pytest_cache/
*.log
logs/
data/
models/
tests/
*.md
!README.md
EOF
```

### **Step 4: Initialize Railway project**

```bash
railway init

# Wybierz opcje:
# - "Create a new project"
# - Nazwa: "btc-trading-bot"
```

### **Step 5: Dodaj PostgreSQL database**

```bash
railway add --database postgresql

# Railway automatycznie:
# - Tworzy database
# - Ustawia DATABASE_URL env variable
# - Łączy z Twoją aplikacją
```

### **Step 6: Dodaj Redis**

```bash
railway add --database redis

# Railway automatycznie:
# - Tworzy Redis instance
# - Ustawia REDIS_URL env variable
```

### **Step 7: Ustaw zmienne środowiskowe**

```bash
# Metoda 1: Pojedynczo
railway variables set BINANCE_API_KEY=<your_api_key>
railway variables set BINANCE_API_SECRET=<your_api_secret>
railway variables set TELEGRAM_BOT_TOKEN=<your_bot_token>
railway variables set TELEGRAM_CHAT_ID=<your_chat_id>

# Metoda 2: Z pliku (UWAGA: nie commituj .env!)
railway variables set --from-file .env
```

### **Step 8: Deploy!**

```bash
railway up

# Railway automatycznie:
# - Builduje Docker image
# - Deployuje aplikację
# - Uruchamia bota
# - Pokazuje logi
```

### **Step 9: Monitor logs**

```bash
railway logs -f

# Lub w przeglądarce:
railway open
```

**GOTOWE!** 🎉 Bot działa w chmurze!

---

## 🌐 **Method 2: Deploy via GitHub (Automatic CD)**

### **Step 1: Push do GitHub**

```bash
cd /home/bimbek/GitHubRepos/BTC_trading_bot

# Initialize git (jeśli jeszcze nie masz)
git init
git add .
git commit -m "Initial commit - Trading Bot"

# Create GitHub repo i push
gh repo create BTC_trading_bot --public --source=. --remote=origin --push
```

### **Step 2: Connect Railway z GitHub**

1. Idź do: https://railway.app/new
2. Kliknij: "Deploy from GitHub repo"
3. Wybierz: BTC_trading_bot
4. Railway automatycznie wykryje Dockerfile!

### **Step 3: Configure deployment**

Railway automatycznie:
- ✅ Wykrywa Dockerfile
- ✅ Builduje aplikację
- ✅ Deployuje

Dodaj zmienne środowiskowe w Railway Dashboard:
- Settings → Variables → Add Variable

### **Step 4: Add databases**

W Railway Dashboard:
1. Kliknij "+ New"
2. Wybierz "Database" → "PostgreSQL"
3. Powtórz dla Redis

Railway automatycznie połączy databases z Twoją aplikacją!

**GOTOWE!** Teraz każdy `git push` automatycznie redeploy aplikację! 🚀

---

## 📋 **Potrzebne zmienne środowiskowe:**

```bash
# Binance API (WYMAGANE)
BINANCE_API_KEY=<your_key>
BINANCE_API_SECRET=<your_secret>
BINANCE_TESTNET=true  # lub false dla live trading

# Telegram Notifications (WYMAGANE)
TELEGRAM_BOT_TOKEN=<your_token>
TELEGRAM_CHAT_ID=<your_chat_id>

# Database (AUTO-GENERATED przez Railway)
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://host:6379

# Trading Configuration (OPCJONALNE)
TRADING_SYMBOL=BTCUSDT
TRADING_INTERVAL=5m
RISK_PERCENTAGE=1.0
MAX_POSITION_SIZE=100

# Strategy (OPCJONALNE)
DEFAULT_STRATEGY=trendfollowing  # lub: scalping, meanreversion, mlenhanced
```

---

## 🔧 **Konfiguracja Railway - Optymalizacja**

### **1. Utwórz `railway.toml`:**

```toml
[build]
builder = "DOCKERFILE"
dockerfilePath = "Dockerfile"

[deploy]
startCommand = "python -m bot.main"
healthcheckPath = "/health"
healthcheckTimeout = 30
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 10
```

### **2. Dodaj health check do bota:**

```python
# bot/api/server.py (dodaj endpoint)

@app.get("/health")
async def health_check():
    """Health check endpoint for Railway"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }
```

### **3. Optimized Dockerfile dla Railway:**

```dockerfile
# Już masz Dockerfile, ale można zoptymalizować:

FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create non-root user
RUN useradd -m -u 1000 botuser && \
    chown -R botuser:botuser /app && \
    mkdir -p /app/logs /app/data /app/models && \
    chown -R botuser:botuser /app/logs /app/data /app/models

USER botuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Run bot
CMD ["python", "-m", "bot.main"]
```

---

## 📊 **Monitoring w Railway**

### **1. View logs:**

```bash
# Real-time logs
railway logs -f

# Last 100 lines
railway logs --tail 100

# Search logs
railway logs | grep "SIGNAL"
railway logs | grep "ERROR"
```

### **2. Railway Dashboard:**

1. Idź do: https://railway.app/dashboard
2. Wybierz projekt: btc-trading-bot
3. Zobacz:
   - 📊 Metrics (CPU, RAM, Network)
   - 📝 Logs (real-time)
   - 🔄 Deployments history
   - ⚙️ Settings

### **3. Setup Alerts:**

Railway Dashboard → Settings → Notifications:
- ✅ Deployment success/failure
- ✅ Service crashes
- ✅ High CPU/RAM usage

---

## 💰 **Koszty i Limity (Darmowy Tier):**

### **Free Tier includes:**
- ⏰ **500 godzin/miesiąc** wykonania
- 💾 **512MB RAM**
- 💿 **1GB storage**
- 🔄 **Unlimited deployments**
- 📊 **Basic monitoring**
- 🗄️ **Databases:** PostgreSQL + Redis included!

### **500 godzin = co to znaczy?**

```
500 godzin / 30 dni = ~16.7 godzin/dzień

Przykłady:
- 7-day paper trading: 7 * 24 = 168h ✅ WYSTARCZY!
- 20-day paper trading: 20 * 24 = 480h ✅ PRAWIE CAŁY MIESIĄC!
- 24/7 przez miesiąc: 30 * 24 = 720h ❌ Przekracza (potrzeba paid)
```

### **Upgrade gdy potrzeba:**

Jeśli przekroczysz 500h, Railway automatycznie:
- 🎁 Dostaniesz $5 credit (za darmo!)
- 💳 Potem ~$0.20/GB RAM/dzień (~$3/miesiąc dla 512MB)

**UWAGA:** Możesz dodać kartę kredytową **bez opłat** aby zwiększyć limit do unlimited!

---

## 🎯 **Use Cases - Który plan?**

| Use Case | Godziny/miesiąc | Free Tier? | Cost |
|----------|-----------------|------------|------|
| **7-day paper trading** | 168h | ✅ YES | $0 |
| **14-day paper trading** | 336h | ✅ YES | $0 |
| **21-day paper trading** | 504h | ⚠️ Prawie | $0.80 |
| **30-day 24/7** | 720h | ❌ NO | ~$3-5 |
| **Production live trading** | 730h | ❌ NO | ~$5-10 |

**Dla Twojego 7-day paper trading:** Całkowicie DARMOWE! 🎉

---

## 🔒 **Security Best Practices:**

### **1. Environment Variables:**

❌ **NIGDY nie commituj:**
```bash
.env
.env.local
.env.testnet
api_keys.txt
secrets.json
```

✅ **Zawsze używaj:**
```bash
# Railway variables (encrypted)
railway variables set KEY=value

# Lub GitHub Secrets + Railway
```

### **2. API Keys:**

✅ **Używaj Binance Testnet** dla paper trading:
```bash
BINANCE_TESTNET=true
BINANCE_API_KEY=<testnet_key>
BINANCE_API_SECRET=<testnet_secret>
```

### **3. Database Security:**

Railway automatycznie:
- ✅ Używa SSL dla PostgreSQL
- ✅ Private networking (tylko Twoja app ma dostęp)
- ✅ Encrypted at rest

### **4. Regular backups:**

```bash
# Backup PostgreSQL database
railway run pg_dump $DATABASE_URL > backup.sql

# Backup Redis (jeśli używasz persistence)
railway run redis-cli --rdb /tmp/dump.rdb
```

---

## ⚠️ **Troubleshooting:**

### **Problem 1: "Out of memory"**

**Rozwiązanie:** Disable TensorFlow dla paper trading
```python
# W bot/main.py
USE_ML = False  # Disable ML dla Railway free tier
```

### **Problem 2: "Build failed"**

```bash
# Check build logs
railway logs

# Często to:
# - Błąd w requirements.txt
# - Missing dependencies
# - Dockerfile syntax error

# Fix i redeploy:
railway up
```

### **Problem 3: "Service crashed"**

```bash
# Check crash logs
railway logs --tail 200

# Najczęstsze przyczyny:
# - Brak zmiennych środowiskowych (API keys)
# - Database connection failed
# - OOM (out of memory)

# Restart service:
railway restart
```

### **Problem 4: "Can't connect to database"**

```bash
# Sprawdź czy DATABASE_URL jest ustawione
railway variables

# Jeśli nie ma, dodaj database:
railway add --database postgresql

# Restart aplikacji:
railway restart
```

---

## 📈 **Scaling Options:**

### **Vertical Scaling (więcej zasobów):**

Railway Dashboard → Settings → Resources:
- 💾 RAM: 512MB → 1GB → 2GB → 4GB
- 🧠 CPU: Shared → Dedicated
- 💿 Storage: 1GB → 10GB → 100GB

**Cost:** ~$0.20/GB RAM/dzień

### **Horizontal Scaling (więcej instancji):**

Railway pozwala uruchomić multiple replicas:
```bash
railway scale --replicas 3

# Ideal dla:
# - High availability
# - Load balancing
# - A/B testing (różne strategie)
```

**Cost:** ~$5-10/replica/miesiąc

---

## 🎉 **Quick Start Checklist:**

- [ ] 1. Zainstaluj Railway CLI: `npm i -g @railway/cli`
- [ ] 2. Login: `railway login`
- [ ] 3. Init project: `railway init`
- [ ] 4. Add PostgreSQL: `railway add --database postgresql`
- [ ] 5. Add Redis: `railway add --database redis`
- [ ] 6. Set env variables: `railway variables set ...`
- [ ] 7. Deploy: `railway up`
- [ ] 8. Monitor: `railway logs -f`
- [ ] 9. ✅ Bot działa w chmurze!

**Total time:** 5 minut! ⚡

---

## 🔗 **Useful Commands:**

```bash
# Status
railway status

# Open dashboard
railway open

# Connect to database
railway connect postgresql
railway connect redis

# Run command in Railway environment
railway run python manage.py migrate

# Delete service (UWAGA!)
railway delete

# List all projects
railway list

# Switch project
railway link <project-id>
```

---

## 📚 **Resources:**

- **Railway Docs:** https://docs.railway.app
- **Railway Discord:** https://discord.gg/railway
- **Railway Blog:** https://blog.railway.app
- **Pricing:** https://railway.app/pricing

---

## 💡 **Pro Tips:**

### **1. Auto-deploy na push:**

```bash
# Railway automatycznie redeploy przy push do GitHub!
git add .
git commit -m "Update strategy"
git push
# Railway automatycznie builduje i deployuje! 🚀
```

### **2. Multiple environments:**

```bash
# Staging
railway link <staging-project-id>
railway up

# Production
railway link <production-project-id>
railway up
```

### **3. Local development z Railway variables:**

```bash
# Pobierz wszystkie zmienne z Railway
railway vars > .env.railway

# Użyj lokalnie
source .env.railway
python -m bot.main
```

### **4. Scheduled tasks (cron):**

Railway obsługuje cron jobs:
```toml
# railway.toml
[deploy]
cron = [
  { schedule = "0 0 * * *", command = "python scripts/daily_report.py" }
]
```

---

## 🎯 **Summary:**

**Railway = Najprostszy sposób na deploy bota w chmurze!**

**Pros:**
- ✅ 5 minut setup
- ✅ 500h/miesiąc darmowo
- ✅ Auto-deploy z GitHub
- ✅ Built-in monitoring
- ✅ Free databases included

**Cons:**
- ⏰ 500h limit (wystarczy na 20+ dni)
- 💾 512MB RAM (może być mało dla ML)
- 💰 ~$5-10/miesiąc dla 24/7 (po free tier)

**Perfect dla:**
- 🧪 Paper trading (7-21 dni)
- 🚀 Quick prototyping
- 📊 Testing strategies w chmurze

**Next:**
Chcesz deploy teraz? Run:
```bash
npm i -g @railway/cli && railway login && railway init && railway up
```

**Za 5 minut:** Bot w chmurze! ☁️🚂🤖

---

**Questions? Issues?** Railway ma świetny support na Discord! 💬
