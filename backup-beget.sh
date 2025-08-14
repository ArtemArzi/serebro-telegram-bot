#!/bin/bash

# Serebro Telegram Bot - Backup Script for Beget VPS
# Automated backup solution optimized for VPS environment

set -e  # Exit on any error

# =============================================================================
# CONFIGURATION
# =============================================================================

PROJECT_DIR="/home/serebro-bot/serebro-telegram-bot"
BACKUP_DIR="/home/serebro-bot/backups"
SERVICE_NAME="serebro-bot"
RETENTION_DAYS=30
COMPRESS_BACKUPS=true

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# =============================================================================
# BACKUP FUNCTIONS
# =============================================================================

create_backup() {
    local backup_type="$1"
    local timestamp=$(date +%Y%m%d_%H%M%S)
    local backup_name="serebro-bot-${backup_type}-${timestamp}"
    
    log_info "Creating $backup_type backup: $backup_name"
    
    # Create backup directory if it doesn't exist
    mkdir -p "$BACKUP_DIR"
    
    case "$backup_type" in
        "full")
            create_full_backup "$backup_name"
            ;;
        "config")
            create_config_backup "$backup_name"
            ;;
        "logs")
            create_logs_backup "$backup_name"
            ;;
        "data")
            create_data_backup "$backup_name"
            ;;
        *)
            log_error "Unknown backup type: $backup_type"
            exit 1
            ;;
    esac
}

create_full_backup() {
    local backup_name="$1"
    local backup_file="$BACKUP_DIR/${backup_name}.tar.gz"
    
    log_info "Creating full project backup..."
    
    # Change to parent directory to include the full project folder
    cd "$(dirname "$PROJECT_DIR")"
    
    # Create compressed archive
    if [ "$COMPRESS_BACKUPS" = true ]; then
        tar -czf "$backup_file" \
            --exclude="$(basename "$PROJECT_DIR")/venv" \
            --exclude="$(basename "$PROJECT_DIR")/.git" \
            --exclude="$(basename "$PROJECT_DIR")/__pycache__" \
            --exclude="$(basename "$PROJECT_DIR")/**/__pycache__" \
            --exclude="$(basename "$PROJECT_DIR")/logs/*.log.*" \
            "$(basename "$PROJECT_DIR")"
    else
        tar -cf "$backup_file" \
            --exclude="$(basename "$PROJECT_DIR")/venv" \
            --exclude="$(basename "$PROJECT_DIR")/.git" \
            --exclude="$(basename "$PROJECT_DIR")/__pycache__" \
            --exclude="$(basename "$PROJECT_DIR")/**/__pycache__" \
            --exclude="$(basename "$PROJECT_DIR")/logs/*.log.*" \
            "$(basename "$PROJECT_DIR")"
    fi
    
    # Verify backup was created
    if [ -f "$backup_file" ]; then
        local size=$(du -h "$backup_file" | cut -f1)
        log_success "Full backup created: $backup_file ($size)"
        echo "$backup_file"
    else
        log_error "Failed to create full backup"
        exit 1
    fi
}

create_config_backup() {
    local backup_name="$1"
    local backup_file="$BACKUP_DIR/${backup_name}.tar.gz"
    
    log_info "Creating configuration backup..."
    
    cd "$PROJECT_DIR"
    
    # Create archive with configuration files
    tar -czf "$backup_file" \
        .env \
        service_account.json \
        config/ \
        *.service \
        requirements*.txt \
        docker-compose.yml \
        Dockerfile \
        *.sh 2>/dev/null || true
    
    if [ -f "$backup_file" ]; then
        local size=$(du -h "$backup_file" | cut -f1)
        log_success "Configuration backup created: $backup_file ($size)"
        echo "$backup_file"
    else
        log_error "Failed to create configuration backup"
        exit 1
    fi
}

create_logs_backup() {
    local backup_name="$1"
    local backup_file="$BACKUP_DIR/${backup_name}.tar.gz"
    
    log_info "Creating logs backup..."
    
    if [ -d "$PROJECT_DIR/logs" ]; then
        cd "$PROJECT_DIR"
        tar -czf "$backup_file" logs/
        
        if [ -f "$backup_file" ]; then
            local size=$(du -h "$backup_file" | cut -f1)
            log_success "Logs backup created: $backup_file ($size)"
            echo "$backup_file"
        else
            log_error "Failed to create logs backup"
            exit 1
        fi
    else
        log_warning "Logs directory not found, skipping logs backup"
    fi
}

create_data_backup() {
    local backup_name="$1"
    local backup_file="$BACKUP_DIR/${backup_name}.tar.gz"
    
    log_info "Creating data backup..."
    
    cd "$PROJECT_DIR"
    
    # Backup data directory and any database files
    tar -czf "$backup_file" \
        data/ \
        *.db \
        *.sqlite \
        *.json 2>/dev/null || true
    
    if [ -f "$backup_file" ]; then
        local size=$(du -h "$backup_file" | cut -f1)
        log_success "Data backup created: $backup_file ($size)"
        echo "$backup_file"
    else
        log_warning "No data files found to backup"
    fi
}

cleanup_old_backups() {
    log_info "Cleaning up old backups (retention: $RETENTION_DAYS days)..."
    
    local deleted_count=0
    
    # Find and delete old backup files
    while IFS= read -r -d '' file; do
        rm "$file"
        ((deleted_count++))
        log_info "Deleted old backup: $(basename "$file")"
    done < <(find "$BACKUP_DIR" -name "serebro-bot-*.tar.gz" -mtime +$RETENTION_DAYS -print0 2>/dev/null)
    
    if [ $deleted_count -gt 0 ]; then
        log_success "Cleaned up $deleted_count old backup files"
    else
        log_info "No old backup files to clean up"
    fi
}

verify_backup() {
    local backup_file="$1"
    
    log_info "Verifying backup integrity..."
    
    if [ ! -f "$backup_file" ]; then
        log_error "Backup file not found: $backup_file"
        return 1
    fi
    
    # Test archive integrity
    if tar -tzf "$backup_file" >/dev/null 2>&1; then
        log_success "Backup integrity verified"
        return 0
    else
        log_error "Backup verification failed - archive may be corrupted"
        return 1
    fi
}

list_backups() {
    log_info "Available backups in $BACKUP_DIR:"
    echo ""
    
    if [ -d "$BACKUP_DIR" ] && [ "$(ls -A "$BACKUP_DIR")" ]; then
        ls -lah "$BACKUP_DIR"/serebro-bot-*.tar.gz 2>/dev/null | \
        awk '{print $9, "(" $5 ")", $6, $7, $8}' | \
        column -t
    else
        log_warning "No backups found"
    fi
    echo ""
}

backup_system_config() {
    local backup_name="serebro-bot-system-$(date +%Y%m%d_%H%M%S)"
    local backup_file="$BACKUP_DIR/${backup_name}.tar.gz"
    
    log_info "Creating system configuration backup..."
    
    # Backup system-level configuration
    sudo tar -czf "$backup_file" \
        /etc/systemd/system/serebro-bot.service \
        /etc/logrotate.d/serebro-bot \
        /etc/fail2ban/jail.local \
        /etc/ufw/ \
        2>/dev/null || true
    
    if [ -f "$backup_file" ]; then
        sudo chown serebro-bot:serebro-bot "$backup_file"
        local size=$(du -h "$backup_file" | cut -f1)
        log_success "System configuration backup created: $backup_file ($size)"
        echo "$backup_file"
    else
        log_warning "System configuration backup failed or no files found"
    fi
}

check_service_status() {
    if systemctl is-active --quiet $SERVICE_NAME; then
        log_info "Service $SERVICE_NAME is running"
        return 0
    else
        log_warning "Service $SERVICE_NAME is not running"
        return 1
    fi
}

# =============================================================================
# MAIN EXECUTION
# =============================================================================

main() {
    local command="${1:-full}"
    
    echo ""
    log_info "Serebro Bot Backup Script for Beget VPS"
    echo "========================================"
    
    case "$command" in
        "full")
            check_service_status
            backup_file=$(create_backup "full")
            verify_backup "$backup_file"
            cleanup_old_backups
            log_success "Full backup completed successfully"
            ;;
        "config")
            backup_file=$(create_backup "config")
            verify_backup "$backup_file"
            log_success "Configuration backup completed"
            ;;
        "logs")
            backup_file=$(create_backup "logs")
            verify_backup "$backup_file"
            log_success "Logs backup completed"
            ;;
        "data")
            backup_file=$(create_backup "data")
            verify_backup "$backup_file"
            log_success "Data backup completed"
            ;;
        "system")
            backup_file=$(backup_system_config)
            if [ ! -z "$backup_file" ]; then
                verify_backup "$backup_file"
                log_success "System configuration backup completed"
            fi
            ;;
        "list")
            list_backups
            ;;
        "cleanup")
            cleanup_old_backups
            ;;
        "help"|"--help"|"-h")
            echo ""
            echo "Usage: $0 [command]"
            echo ""
            echo "Commands:"
            echo "  full      Create full project backup (default)"
            echo "  config    Backup configuration files only"
            echo "  logs      Backup log files only"
            echo "  data      Backup data files only"
            echo "  system    Backup system configuration files"
            echo "  list      List available backups"
            echo "  cleanup   Remove old backups"
            echo "  help      Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                    # Create full backup"
            echo "  $0 config             # Backup configuration only"
            echo "  $0 list               # List available backups"
            echo ""
            echo "Backup location: $BACKUP_DIR"
            echo "Retention period: $RETENTION_DAYS days"
            echo ""
            ;;
        *)
            log_error "Unknown command: $command"
            echo "Use '$0 help' for usage information"
            exit 1
            ;;
    esac
    
    echo ""
}

# Check if running as correct user
if [ "$(whoami)" != "serebro-bot" ] && [ "$1" != "system" ]; then
    log_warning "Switching to serebro-bot user..."
    exec sudo -u serebro-bot "$0" "$@"
fi

# Execute main function
main "$@"