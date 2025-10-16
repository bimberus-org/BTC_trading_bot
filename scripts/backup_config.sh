#!/bin/bash
#
# Automated backup script for trading bot
# Backs up: config files, database, bot state
# Retention: 7 days
#

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
BACKUP_DIR="$PROJECT_DIR/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="backup_${TIMESTAMP}"
RETENTION_DAYS=7

# Database configuration (read from .env if exists)
if [ -f "$PROJECT_DIR/.env" ]; then
    source "$PROJECT_DIR/.env"
fi

POSTGRES_HOST=${POSTGRES_HOST:-localhost}
POSTGRES_PORT=${POSTGRES_PORT:-5432}
POSTGRES_DB=${POSTGRES_DB:-trading_bot}
POSTGRES_USER=${POSTGRES_USER:-trading_bot}
POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-}

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Create backup directory
create_backup_dir() {
    mkdir -p "$BACKUP_DIR/$BACKUP_NAME"
    log_info "Created backup directory: $BACKUP_DIR/$BACKUP_NAME"
}

# Backup configuration files
backup_config() {
    log_info "Backing up configuration files..."
    
    # Backup .env files
    for env_file in "$PROJECT_DIR"/.env*; do
        if [ -f "$env_file" ]; then
            filename=$(basename "$env_file")
            cp "$env_file" "$BACKUP_DIR/$BACKUP_NAME/$filename"
            log_info "  ✓ Backed up: $filename"
        fi
    done
    
    # Backup config directory if exists
    if [ -d "$PROJECT_DIR/config" ]; then
        cp -r "$PROJECT_DIR/config" "$BACKUP_DIR/$BACKUP_NAME/"
        log_info "  ✓ Backed up: config directory"
    fi
    
    # Backup docker-compose.yml
    if [ -f "$PROJECT_DIR/docker-compose.yml" ]; then
        cp "$PROJECT_DIR/docker-compose.yml" "$BACKUP_DIR/$BACKUP_NAME/"
        log_info "  ✓ Backed up: docker-compose.yml"
    fi
    
    # Backup requirements.txt
    if [ -f "$PROJECT_DIR/requirements.txt" ]; then
        cp "$PROJECT_DIR/requirements.txt" "$BACKUP_DIR/$BACKUP_NAME/"
        log_info "  ✓ Backed up: requirements.txt"
    fi
}

# Backup database
backup_database() {
    log_info "Backing up PostgreSQL database..."
    
    # Check if database is accessible
    if ! command -v pg_dump &> /dev/null; then
        log_warn "pg_dump not found, skipping database backup"
        log_warn "Install postgresql-client: sudo apt-get install postgresql-client"
        return 1
    fi
    
    # Try to backup using pg_dump
    PGPASSWORD="$POSTGRES_PASSWORD" pg_dump \
        -h "$POSTGRES_HOST" \
        -p "$POSTGRES_PORT" \
        -U "$POSTGRES_USER" \
        -d "$POSTGRES_DB" \
        -F c \
        -f "$BACKUP_DIR/$BACKUP_NAME/database.dump" 2>/dev/null
    
    if [ $? -eq 0 ]; then
        log_info "  ✓ Database backed up successfully"
        
        # Get database size
        DB_SIZE=$(du -h "$BACKUP_DIR/$BACKUP_NAME/database.dump" | cut -f1)
        log_info "  Database backup size: $DB_SIZE"
    else
        log_warn "  Could not backup database (might not be running)"
    fi
}

# Backup bot state and logs
backup_state() {
    log_info "Backing up bot state and logs..."
    
    # Backup data directory
    if [ -d "$PROJECT_DIR/data" ]; then
        cp -r "$PROJECT_DIR/data" "$BACKUP_DIR/$BACKUP_NAME/"
        log_info "  ✓ Backed up: data directory"
    fi
    
    # Backup recent logs (last 7 days)
    if [ -d "$PROJECT_DIR/logs" ]; then
        mkdir -p "$BACKUP_DIR/$BACKUP_NAME/logs"
        find "$PROJECT_DIR/logs" -name "*.log" -mtime -7 -exec cp {} "$BACKUP_DIR/$BACKUP_NAME/logs/" \;
        log_count=$(ls -1 "$BACKUP_DIR/$BACKUP_NAME/logs" 2>/dev/null | wc -l)
        if [ $log_count -gt 0 ]; then
            log_info "  ✓ Backed up: $log_count log files"
        fi
    fi
}

# Create backup manifest
create_manifest() {
    log_info "Creating backup manifest..."
    
    MANIFEST="$BACKUP_DIR/$BACKUP_NAME/MANIFEST.txt"
    
    cat > "$MANIFEST" << EOF
Trading Bot Backup Manifest
===========================
Backup Date: $(date)
Backup Name: $BACKUP_NAME
Host: $(hostname)
User: $(whoami)

Contents:
---------
EOF
    
    # List all backed up files
    find "$BACKUP_DIR/$BACKUP_NAME" -type f -exec echo "  - {}" \; >> "$MANIFEST"
    
    # Add sizes
    echo "" >> "$MANIFEST"
    echo "Sizes:" >> "$MANIFEST"
    du -sh "$BACKUP_DIR/$BACKUP_NAME"/* >> "$MANIFEST"
    
    log_info "  ✓ Manifest created"
}

# Compress backup
compress_backup() {
    log_info "Compressing backup..."
    
    cd "$BACKUP_DIR"
    tar -czf "${BACKUP_NAME}.tar.gz" "$BACKUP_NAME"
    
    if [ $? -eq 0 ]; then
        # Get compressed size
        COMPRESSED_SIZE=$(du -h "${BACKUP_NAME}.tar.gz" | cut -f1)
        log_info "  ✓ Backup compressed: $COMPRESSED_SIZE"
        
        # Remove uncompressed directory
        rm -rf "$BACKUP_NAME"
        log_info "  ✓ Cleaned up temporary files"
    else
        log_error "Failed to compress backup"
        return 1
    fi
}

# Cleanup old backups
cleanup_old_backups() {
    log_info "Cleaning up old backups (keeping last $RETENTION_DAYS days)..."
    
    # Find and delete old backups
    DELETED=$(find "$BACKUP_DIR" -name "backup_*.tar.gz" -mtime +$RETENTION_DAYS -delete -print | wc -l)
    
    if [ $DELETED -gt 0 ]; then
        log_info "  ✓ Deleted $DELETED old backup(s)"
    else
        log_info "  ✓ No old backups to delete"
    fi
    
    # Show current backups
    CURRENT_COUNT=$(ls -1 "$BACKUP_DIR"/backup_*.tar.gz 2>/dev/null | wc -l)
    log_info "  Current backups: $CURRENT_COUNT"
}

# Upload to cloud (optional)
upload_to_cloud() {
    # This is a placeholder for cloud upload
    # Implement based on your cloud provider (S3, GCS, Azure, etc.)
    
    if [ -n "$BACKUP_UPLOAD_ENABLED" ] && [ "$BACKUP_UPLOAD_ENABLED" = "true" ]; then
        log_info "Uploading to cloud storage..."
        
        # Example for AWS S3:
        # aws s3 cp "$BACKUP_DIR/${BACKUP_NAME}.tar.gz" "s3://your-bucket/backups/"
        
        # Example for rclone (supports many providers):
        # rclone copy "$BACKUP_DIR/${BACKUP_NAME}.tar.gz" "remote:backups/"
        
        log_warn "Cloud upload not configured (set BACKUP_UPLOAD_ENABLED=true in .env)"
    fi
}

# Main execution
main() {
    echo "======================================"
    echo "  Trading Bot Backup Script"
    echo "======================================"
    echo ""
    
    log_info "Starting backup process..."
    echo ""
    
    # Execute backup steps
    create_backup_dir
    backup_config
    backup_database
    backup_state
    create_manifest
    compress_backup
    cleanup_old_backups
    upload_to_cloud
    
    echo ""
    log_info "Backup completed successfully!"
    log_info "Backup location: $BACKUP_DIR/${BACKUP_NAME}.tar.gz"
    
    # Show backup size
    if [ -f "$BACKUP_DIR/${BACKUP_NAME}.tar.gz" ]; then
        FINAL_SIZE=$(du -h "$BACKUP_DIR/${BACKUP_NAME}.tar.gz" | cut -f1)
        log_info "Total backup size: $FINAL_SIZE"
    fi
    
    echo ""
    echo "======================================"
}

# Run main function
main "$@"
