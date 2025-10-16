#!/bin/bash
#
# Setup cron job for automatic backups
#

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_SCRIPT="$SCRIPT_DIR/backup_config.sh"

echo "Setting up automatic backup cron job..."
echo ""

# Create cron job (runs daily at 2 AM)
CRON_SCHEDULE="0 2 * * *"
CRON_JOB="$CRON_SCHEDULE $BACKUP_SCRIPT >> $SCRIPT_DIR/../logs/backup.log 2>&1"

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "$BACKUP_SCRIPT"; then
    echo "⚠️  Cron job already exists!"
    echo ""
    echo "Current cron jobs:"
    crontab -l | grep "$BACKUP_SCRIPT"
    echo ""
    read -p "Do you want to replace it? (yes/no): " confirm
    if [ "$confirm" != "yes" ]; then
        echo "Setup cancelled"
        exit 0
    fi
    # Remove old cron job
    crontab -l | grep -v "$BACKUP_SCRIPT" | crontab -
fi

# Add new cron job
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✓ Cron job added successfully!"
echo ""
echo "Backup schedule: Daily at 2:00 AM"
echo "Backup script: $BACKUP_SCRIPT"
echo "Log file: $SCRIPT_DIR/../logs/backup.log"
echo ""
echo "To view cron jobs: crontab -l"
echo "To remove cron job: crontab -e"
echo ""

# Test backup now
read -p "Do you want to run a test backup now? (yes/no): " test_backup
if [ "$test_backup" = "yes" ]; then
    echo ""
    echo "Running test backup..."
    "$BACKUP_SCRIPT"
fi
