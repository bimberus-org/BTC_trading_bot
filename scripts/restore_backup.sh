#!/bin/bash
#
# Restore backup script for trading bot
#

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
BACKUP_DIR="$PROJECT_DIR/backups"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# List available backups
list_backups() {
    echo -e "${BLUE}Available Backups:${NC}"
    echo ""
    
    if [ ! -d "$BACKUP_DIR" ] || [ -z "$(ls -A $BACKUP_DIR/*.tar.gz 2>/dev/null)" ]; then
        log_warn "No backups found in $BACKUP_DIR"
        exit 1
    fi
    
    ls -lh "$BACKUP_DIR"/*.tar.gz | awk '{print NR". "$9" ("$5")"}'
    echo ""
}

# Select backup
select_backup() {
    list_backups
    
    read -p "Enter backup number to restore (or 'q' to quit): " choice
    
    if [ "$choice" = "q" ]; then
        log_info "Restore cancelled"
        exit 0
    fi
    
    BACKUP_FILE=$(ls -1 "$BACKUP_DIR"/*.tar.gz | sed -n "${choice}p")
    
    if [ -z "$BACKUP_FILE" ]; then
        log_error "Invalid selection"
        exit 1
    fi
    
    log_info "Selected: $(basename $BACKUP_FILE)"
}

# Confirm restore
confirm_restore() {
    echo ""
    log_warn "⚠️  WARNING: This will overwrite current configuration!"
    echo ""
    read -p "Are you sure you want to restore? (yes/no): " confirm
    
    if [ "$confirm" != "yes" ]; then
        log_info "Restore cancelled"
        exit 0
    fi
}

# Extract backup
extract_backup() {
    log_info "Extracting backup..."
    
    TEMP_DIR="$BACKUP_DIR/temp_restore"
    mkdir -p "$TEMP_DIR"
    
    tar -xzf "$BACKUP_FILE" -C "$TEMP_DIR"
    
    # Find extracted directory
    EXTRACTED_DIR=$(ls -d "$TEMP_DIR"/backup_* 2>/dev/null | head -1)
    
    if [ -z "$EXTRACTED_DIR" ]; then
        log_error "Failed to extract backup"
        exit 1
    fi
    
    log_info "  ✓ Backup extracted"
}

# Restore configuration
restore_config() {
    log_info "Restoring configuration files..."
    
    # Restore .env files
    for env_file in "$EXTRACTED_DIR"/.env*; do
        if [ -f "$env_file" ]; then
            filename=$(basename "$env_file")
            cp "$env_file" "$PROJECT_DIR/$filename"
            log_info "  ✓ Restored: $filename"
        fi
    done
    
    # Restore config directory
    if [ -d "$EXTRACTED_DIR/config" ]; then
        cp -r "$EXTRACTED_DIR/config" "$PROJECT_DIR/"
        log_info "  ✓ Restored: config directory"
    fi
    
    # Restore docker-compose.yml
    if [ -f "$EXTRACTED_DIR/docker-compose.yml" ]; then
        cp "$EXTRACTED_DIR/docker-compose.yml" "$PROJECT_DIR/"
        log_info "  ✓ Restored: docker-compose.yml"
    fi
}

# Restore database
restore_database() {
    if [ ! -f "$EXTRACTED_DIR/database.dump" ]; then
        log_warn "No database backup found, skipping"
        return 0
    fi
    
    log_info "Restoring database..."
    
    # Source .env
    if [ -f "$PROJECT_DIR/.env" ]; then
        source "$PROJECT_DIR/.env"
    fi
    
    POSTGRES_HOST=${POSTGRES_HOST:-localhost}
    POSTGRES_PORT=${POSTGRES_PORT:-5432}
    POSTGRES_DB=${POSTGRES_DB:-trading_bot}
    POSTGRES_USER=${POSTGRES_USER:-trading_bot}
    
    # Check if pg_restore is available
    if ! command -v pg_restore &> /dev/null; then
        log_warn "pg_restore not found, skipping database restore"
        return 1
    fi
    
    # Drop and recreate database
    log_warn "Dropping existing database..."
    PGPASSWORD="$POSTGRES_PASSWORD" dropdb \
        -h "$POSTGRES_HOST" \
        -p "$POSTGRES_PORT" \
        -U "$POSTGRES_USER" \
        "$POSTGRES_DB" 2>/dev/null || true
    
    PGPASSWORD="$POSTGRES_PASSWORD" createdb \
        -h "$POSTGRES_HOST" \
        -p "$POSTGRES_PORT" \
        -U "$POSTGRES_USER" \
        "$POSTGRES_DB"
    
    # Restore
    PGPASSWORD="$POSTGRES_PASSWORD" pg_restore \
        -h "$POSTGRES_HOST" \
        -p "$POSTGRES_PORT" \
        -U "$POSTGRES_USER" \
        -d "$POSTGRES_DB" \
        "$EXTRACTED_DIR/database.dump"
    
    if [ $? -eq 0 ]; then
        log_info "  ✓ Database restored successfully"
    else
        log_error "Failed to restore database"
        return 1
    fi
}

# Cleanup
cleanup() {
    log_info "Cleaning up temporary files..."
    rm -rf "$TEMP_DIR"
    log_info "  ✓ Cleanup complete"
}

# Main
main() {
    echo "======================================"
    echo "  Trading Bot Restore Script"
    echo "======================================"
    echo ""
    
    select_backup
    confirm_restore
    extract_backup
    restore_config
    restore_database
    cleanup
    
    echo ""
    log_info "Restore completed successfully!"
    echo ""
    log_info "Next steps:"
    log_info "  1. Verify configuration files"
    log_info "  2. Restart the bot"
    echo ""
    echo "======================================"
}

main "$@"
