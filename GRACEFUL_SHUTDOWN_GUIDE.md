# 🛑 Graceful Shutdown & Recovery Guide

## Overview

Bot posiada teraz kompletny system graceful shutdown, structured logging i automatycznych backupów!

## ✨ Features

### 1. Graceful Shutdown
- ✅ Signal handlers (SIGTERM, SIGINT)
- ✅ Stop accepting new signals
- ✅ Close all open positions
- ✅ Save final state to database
- ✅ Graceful disconnect from exchange
- ✅ Send shutdown notification

### 2. Structured Logging
- ✅ JSON format dla łatwej analizy
- ✅ Contextual logging z dodatkowymi polami
- ✅ Critical alerts na Telegram
- ✅ Trading-specific log methods
- ✅ Anti-spam dla duplikatów

### 3. Automated Backups
- ✅ Config files (.env, docker-compose.yml)
- ✅ PostgreSQL database
- ✅ Bot state i logs
- ✅ Compression (tar.gz)
- ✅ Retention policy (7 days)
- ✅ Cron job setup

---

## 🚀 Quick Start

### Graceful Shutdown

```python
from bot.core.shutdown_handler import get_shutdown_handler

# Get handler
handler = get_shutdown_handler()

# Register custom cleanup tasks
handler.register_cleanup(my_cleanup_function, "My Cleanup")

# In your main bot loop
while not handler.should_shutdown():
    await bot.run_iteration()

# Execute shutdown
await handler.shutdown(
    bot=bot,
    database_manager=db,
    notification_manager=telegram,
    metrics_collector=metrics
)
```

### Structured Logging

```python
from bot.utils.structured_logger import setup_structured_logging, get_structured_logger

# Setup (once at startup)
setup_structured_logging(
    level="INFO",
    json_format=True,
    log_file="logs/bot.log",
    notification_manager=telegram  # For critical alerts
)

# Use in your code
logger = get_structured_logger(__name__)

# Standard logging
logger.info("Bot started", version="1.0.0", environment="production")

# Trading-specific logging
logger.signal_generated(
    strategy="TrendFollowing",
    symbol="BTCUSDT",
    signal_type="BUY",
    price=111500.00,
    confidence=0.85
)

logger.trade_executed(
    order_id="123456",
    symbol="BTCUSDT",
    side="BUY",
    quantity=0.001,
    price=111500.00,
    status="FILLED"
)

logger.position_closed(
    position_id="POS_001",
    symbol="BTCUSDT",
    side="LONG",
    pnl=150.50,
    duration_seconds=3600
)
```

### Automated Backups

```bash
# Run backup manually
./scripts/backup_config.sh

# Setup automatic daily backups (2 AM)
./scripts/setup_cron.sh

# Restore from backup
./scripts/restore_backup.sh
```

---

## 📋 Graceful Shutdown Process

### Step-by-Step

1. **Signal Received** (SIGTERM or SIGINT)
   - Handler catches signal
   - Sets `shutdown_requested = True`

2. **Stop Accepting Signals**
   - Bot stops processing new trading signals
   - Current operations finish

3. **Close Open Positions**
   - Fetches all open positions from database
   - Places market orders to close each position
   - Calculates P&L for each
   - Updates database

4. **Save Final State**
   - Fetches current balances
   - Calculates daily statistics
   - Saves bot state to database
   - Marks bot as not running

5. **Execute Cleanup Tasks**
   - Runs registered cleanup functions
   - Each task is isolated (errors don't stop others)

6. **Disconnect from Exchange**
   - Gracefully closes WebSocket connections
   - Cleans up API clients

7. **Send Notification**
   - Sends summary to Telegram
   - Includes duration, errors (if any)
   - Timestamp

### Usage in Bot

```python
import asyncio
from bot.core.shutdown_handler import get_shutdown_handler, wait_for_shutdown

async def main():
    # Initialize
    bot = TradingBot()
    handler = get_shutdown_handler()
    
    # Register cleanup
    handler.register_cleanup(bot.cleanup, "Bot cleanup")
    
    # Start bot
    bot_task = asyncio.create_task(bot.run())
    
    # Wait for shutdown signal
    await wait_for_shutdown()
    
    # Execute graceful shutdown
    await handler.shutdown(
        bot=bot,
        database_manager=bot.db,
        notification_manager=bot.telegram
    )
    
    # Cancel bot task
    bot_task.cancel()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 📊 Structured Logging

### JSON Format

Each log entry is a JSON object:

```json
{
  "timestamp": "2025-10-16T14:30:00.123456Z",
  "level": "INFO",
  "logger": "bot.strategies.trend_following",
  "message": "Signal generated: BUY BTCUSDT",
  "module": "trend_following",
  "function": "analyze",
  "line": 123,
  "strategy": "TrendFollowing",
  "symbol": "BTCUSDT",
  "signal_type": "BUY",
  "price": 111500.00,
  "confidence": 0.85,
  "event_type": "signal_generated"
}
```

### Critical Alerts

Automatically sent to Telegram for:
- ❌ **ERROR** level and above
- 🚨 **CRITICAL** errors
- ⚠️ Exchange disconnections
- 💾 Database errors
- 🔴 Position stuck errors

**Anti-spam:** Same alert sent max once per 5 minutes.

### Custom Context

Add context to any log:

```python
logger.info(
    "Order executed",
    order_id="123456",
    symbol="BTCUSDT",
    side="BUY",
    quantity=0.001,
    price=111500.00,
    latency_ms=150
)
```

### Log Analysis

With JSON logs, you can use tools like:

**jq (command line):**
```bash
# Filter ERROR logs
cat logs/bot.log | jq 'select(.level == "ERROR")'

# Count signals by strategy
cat logs/bot.log | jq 'select(.event_type == "signal_generated") | .strategy' | sort | uniq -c

# Average trade latency
cat logs/bot.log | jq 'select(.latency_ms) | .latency_ms' | awk '{sum+=$1; count++} END {print sum/count}'
```

**ELK Stack (Elasticsearch, Logstash, Kibana):**
```bash
# Send logs to Logstash
cat logs/bot.log | nc logstash-host 5000
```

**Loki + Grafana:**
```yaml
# promtail config
- job_name: trading_bot
  static_configs:
  - targets:
      - localhost
    labels:
      job: trading_bot
      __path__: /path/to/logs/bot.log
```

---

## 💾 Automated Backups

### What Gets Backed Up

```
backup_YYYYMMDD_HHMMSS.tar.gz
├── .env                    # Production config
├── .env.demo               # Demo config
├── .env.test               # Test config
├── config/                 # Config directory
├── docker-compose.yml      # Docker setup
├── requirements.txt        # Dependencies
├── database.dump           # PostgreSQL dump
├── data/                   # Bot data
├── logs/                   # Recent logs (7 days)
└── MANIFEST.txt            # Backup manifest
```

### Backup Script Options

```bash
# Manual backup
./scripts/backup_config.sh

# Backup to custom location
BACKUP_DIR=/mnt/external/backups ./scripts/backup_config.sh

# Enable cloud upload (requires configuration)
BACKUP_UPLOAD_ENABLED=true ./scripts/backup_config.sh
```

### Restore Process

```bash
# Interactive restore
./scripts/restore_backup.sh

# Steps:
# 1. Shows available backups
# 2. Select backup number
# 3. Confirm restore (⚠️ overwrites current config)
# 4. Extracts backup
# 5. Restores config files
# 6. Restores database (optional)
# 7. Cleanup
```

### Cron Setup

```bash
# Setup automatic backups (daily at 2 AM)
./scripts/setup_cron.sh

# Manual cron entry
crontab -e

# Add this line:
0 2 * * * /path/to/BTC_trading_bot/scripts/backup_config.sh >> /path/to/logs/backup.log 2>&1
```

### Retention Policy

- Backups older than 7 days are automatically deleted
- Change retention: edit `RETENTION_DAYS` in `backup_config.sh`
- Manual cleanup: `find backups/ -name "*.tar.gz" -mtime +7 -delete`

### Cloud Upload

Configure cloud upload in `.env`:

```bash
# Enable cloud upload
BACKUP_UPLOAD_ENABLED=true

# AWS S3
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_BUCKET=your-backup-bucket

# Or use rclone (supports 40+ providers)
# Install: curl https://rclone.org/install.sh | sudo bash
# Configure: rclone config
```

Edit `backup_config.sh` to enable:

```bash
# AWS S3 example
upload_to_cloud() {
    if [ "$BACKUP_UPLOAD_ENABLED" = "true" ]; then
        aws s3 cp "$BACKUP_DIR/${BACKUP_NAME}.tar.gz" \
            "s3://$AWS_BUCKET/backups/"
    fi
}

# Rclone example (any provider)
upload_to_cloud() {
    if [ "$BACKUP_UPLOAD_ENABLED" = "true" ]; then
        rclone copy "$BACKUP_DIR/${BACKUP_NAME}.tar.gz" \
            "remote:backups/"
    fi
}
```

---

## 🧪 Testing

### Test Graceful Shutdown

```bash
# Start bot
python3 -m bot.main &
BOT_PID=$!

# Wait a bit
sleep 10

# Send SIGTERM (graceful)
kill -TERM $BOT_PID

# Check logs
tail -f logs/bot.log
```

### Test Structured Logging

```python
# test_structured_logging.py
from bot.utils.structured_logger import setup_structured_logging, get_structured_logger

setup_structured_logging(level="DEBUG", json_format=True)
logger = get_structured_logger("test")

logger.info("Test message", test_field="value", number=42)
logger.error("Test error", error_code="E001")
logger.signal_generated("TestStrategy", "BTCUSDT", "BUY", 111500.00)
```

### Test Backup

```bash
# Run backup
./scripts/backup_config.sh

# Check backup
ls -lh backups/

# View manifest
tar -xzOf backups/backup_*.tar.gz backup_*/MANIFEST.txt

# Test restore (careful!)
./scripts/restore_backup.sh
```

---

## 🔧 Configuration

### Environment Variables

```bash
# .env
# Backup settings
BACKUP_DIR=./backups
RETENTION_DAYS=7
BACKUP_UPLOAD_ENABLED=false

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
LOG_FILE=logs/bot.log
CRITICAL_ALERTS_ENABLED=true
ALERT_MIN_INTERVAL=300  # seconds
```

### Customize Shutdown

```python
# Add custom cleanup
handler = get_shutdown_handler()

async def my_cleanup():
    # Your cleanup logic
    await my_service.disconnect()
    my_resource.close()

handler.register_cleanup(my_cleanup, "My Service")
```

### Customize Logging

```python
# Custom formatter
class MyFormatter(JSONFormatter):
    def format(self, record):
        data = super().format(record)
        # Add custom fields
        data['environment'] = os.getenv('ENVIRONMENT')
        return json.dumps(data)

# Use custom formatter
handler = logging.StreamHandler()
handler.setFormatter(MyFormatter())
logging.root.addHandler(handler)
```

---

## 📈 Monitoring

### Log Metrics

Track in Prometheus:

```python
from bot.monitoring.metrics import MetricsCollector

metrics = MetricsCollector()

# Count log events
metrics.log_events = Counter(
    'trading_log_events_total',
    'Total log events',
    ['level', 'logger']
)

# Track errors
@logger.error
def log_with_metric(*args, **kwargs):
    metrics.log_events.labels(level='ERROR', logger=logger.name).inc()
```

### Backup Monitoring

```bash
# Check last backup
ls -lth backups/ | head -2

# Check backup age
find backups/ -name "*.tar.gz" -mtime 0 -ls  # Today's backup

# Alert if no backup in 2 days
if ! find backups/ -name "*.tar.gz" -mtime -2 -ls | grep -q .; then
    echo "WARNING: No backup in last 2 days!"
fi
```

---

## 🆘 Troubleshooting

### Shutdown Hangs

```bash
# If shutdown takes too long, force kill
kill -9 $BOT_PID

# Check what's blocking
# - Open positions not closing
# - Database connection timeout
# - Exchange API not responding
```

### Logs Not JSON

```python
# Check setup
setup_structured_logging(json_format=True)  # Make sure this is True

# Check handlers
for handler in logging.root.handlers:
    print(type(handler.formatter))  # Should be JSONFormatter
```

### Backup Fails

```bash
# Check permissions
ls -la scripts/*.sh

# Check disk space
df -h

# Check database connection
pg_isready -h localhost -p 5432

# Manual database backup
pg_dump -U trading_bot trading_bot > manual_backup.sql
```

---

## 📚 References

- **Signal Handling:** Python `signal` module
- **Structured Logging:** JSON logging best practices
- **Backup:** `pg_dump`, `tar`, `cron`
- **Recovery:** PostgreSQL `pg_restore`

---

**Status:** ✅ Production Ready  
**Last Updated:** 2025-10-16
