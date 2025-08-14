#!/bin/bash

# Serebro Telegram Bot - Recovery Script for Beget VPS
# Automated recovery and restoration from backups

set -e  # Exit on any error

# =============================================================================
# CONFIGURATION
# =============================================================================

PROJECT_DIR="/home/serebro-bot/serebro-telegram-bot"
BACKUP_DIR="/home/serebro-bot/backups"
EMERGENCY_BACKUP_DIR="/home/serebro-bot/emergency-backup"
SERVICE_NAME="serebro-bot"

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

confirm_action() {
    local message="$1"
    echo -e "${YELLOW}$message${NC}"
    read -p "Are you sure you want to continue? (yes/no): " response
    case "$response" in
        [yY][eE][sS]|[yY])
            return 0
            ;;
        *)
            log_info "Operation cancelled by user"
            exit 0
            ;;
    esac
}

# =============================================================================
# RESTORATION FUNCTIONS
# =============================================================================

list_available_backups() {
    log_info "Available backups:"
    echo ""
    
    if [ -d "$BACKUP_DIR" ] && [ "$(ls -A "$BACKUP_DIR")" ]; then
        echo "Full backups:"
        ls -lah "$BACKUP_DIR"/serebro-bot-full-*.tar.gz 2>/dev/null | \
        awk '{print "  " NR ") " $9 " (" $5 ", " $6 " " $7 " " $8 ")"}' || \
        echo "  No full backups found"
        
        echo ""
        echo "Configuration backups:"
        ls -lah "$BACKUP_DIR"/serebro-bot-config-*.tar.gz 2>/dev/null | \
        awk '{print "  " NR ") " $9 " (" $5 ", " $6 " " $7 " " $8 ")"}' || \
        echo "  No configuration backups found"
        
        echo ""
        echo "System backups:"
        ls -lah "$BACKUP_DIR"/serebro-bot-system-*.tar.gz 2>/dev/null | \
        awk '{print "  " NR ") " $9 " (" $5 ", " $6 " " $7 " " $8 ")"}' || \
        echo "  No system backups found"
    else
        log_warning "No backup directory found or no backups available"
        exit 1
    fi
    echo ""
}

verify_backup_file() {
    local backup_file="$1"
    
    if [ ! -f "$backup_file" ]; then
        log_error "Backup file not found: $backup_file"
        exit 1
    fi
    
    log_info "Verifying backup file integrity..."
    if ! tar -tzf "$backup_file" >/dev/null 2>&1; then
        log_error "Backup file is corrupted or invalid: $backup_file"
        exit 1
    fi
    
    log_success "Backup file verification passed"
}

create_emergency_backup() {
    log_info "Creating emergency backup of current state..."
    
    mkdir -p "$EMERGENCY_BACKUP_DIR"
    
    local emergency_backup="$EMERGENCY_BACKUP_DIR/pre-restore-$(date +%Y%m%d_%H%M%S).tar.gz"
    
    if [ -d "$PROJECT_DIR" ] && [ "$(ls -A "$PROJECT_DIR" 2>/dev/null)" ]; then
        cd "$(dirname "$PROJECT_DIR")"
        tar -czf "$emergency_backup" "$(basename "$PROJECT_DIR")" 2>/dev/null || true
        
        if [ -f "$emergency_backup" ]; then
            local size=$(du -h "$emergency_backup" | cut -f1)
            log_success "Emergency backup created: $emergency_backup ($size)"
        else
            log_warning "Failed to create emergency backup"
        fi
    else
        log_info "No existing installation to backup"
    fi
}

stop_service() {
    log_info "Stopping $SERVICE_NAME service..."
    
    if systemctl is-active --quiet $SERVICE_NAME; then
        sudo systemctl stop $SERVICE_NAME
        log_success "Service stopped"
    else
        log_info "Service was not running"
    fi
}

start_service() {
    log_info "Starting $SERVICE_NAME service..."
    
    sudo systemctl daemon-reload
    sudo systemctl start $SERVICE_NAME
    
    # Wait a bit and check status
    sleep 5
    if systemctl is-active --quiet $SERVICE_NAME; then
        log_success "Service started successfully"
        return 0
    else
        log_error "Service failed to start"
        return 1
    fi
}

restore_full_backup() {
    local backup_file="$1"
    
    log_info "Restoring full backup: $(basename "$backup_file")"
    
    verify_backup_file "$backup_file"
    
    confirm_action "This will completely replace the current installation with the backup."
    
    # Stop service
    stop_service
    
    # Create emergency backup
    create_emergency_backup
    
    # Clear current installation
    log_info "Clearing current installation..."
    if [ -d "$PROJECT_DIR" ]; then
        rm -rf "$PROJECT_DIR"/*
        rm -rf "$PROJECT_DIR"/.[^.]*  # Remove hidden files except . and ..
    else
        mkdir -p "$PROJECT_DIR"
    fi
    
    # Extract backup
    log_info "Extracting backup..."
    cd "$(dirname "$PROJECT_DIR")"
    tar -xzf "$backup_file"
    
    # Set proper ownership
    log_info "Setting file permissions..."
    chown -R serebro-bot:serebro-bot "$PROJECT_DIR"
    chmod 600 "$PROJECT_DIR/.env" 2>/dev/null || true
    chmod 600 "$PROJECT_DIR/service_account.json" 2>/dev/null || true
    chmod +x "$PROJECT_DIR"/*.sh 2>/dev/null || true
    
    # Recreate virtual environment
    log_info "Recreating virtual environment..."
    cd "$PROJECT_DIR"
    python3 -m venv venv
    source venv/bin/activate
    
    # Install dependencies
    if [ -f "requirements-production.txt" ]; then
        pip install -r requirements-production.txt
    elif [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
    else
        log_warning "No requirements file found"
    fi
    
    # Start service
    if start_service; then
        log_success "Full backup restoration completed successfully"
    else
        log_error "Service failed to start after restoration"
        log_info "Check logs: sudo journalctl -u $SERVICE_NAME -n 20"
        exit 1
    fi
}

restore_config_backup() {
    local backup_file="$1"
    
    log_info "Restoring configuration backup: $(basename "$backup_file")"
    
    verify_backup_file "$backup_file"
    
    confirm_action "This will replace current configuration files with the backup."
    
    # Stop service
    stop_service
    
    # Extract configuration files
    log_info "Extracting configuration files..."
    cd "$PROJECT_DIR"
    tar -xzf "$backup_file"
    
    # Set proper permissions
    chown -R serebro-bot:serebro-bot "$PROJECT_DIR"
    chmod 600 .env 2>/dev/null || true
    chmod 600 service_account.json 2>/dev/null || true
    chmod +x *.sh 2>/dev/null || true
    
    # Reinstall systemd service if present
    if [ -f "serebro-bot.service" ]; then
        sudo cp serebro-bot.service /etc/systemd/system/
        sudo systemctl daemon-reload
        log_info "Systemd service updated"
    fi
    
    # Start service
    if start_service; then
        log_success "Configuration restoration completed successfully"
    else
        log_error "Service failed to start after configuration restoration"
        exit 1
    fi
}

restore_system_backup() {
    local backup_file="$1"
    
    log_info "Restoring system configuration backup: $(basename "$backup_file")"
    
    verify_backup_file "$backup_file"
    
    confirm_action "This will replace system configuration files. This requires sudo privileges."
    
    # Stop service
    stop_service
    
    # Extract system configuration
    log_info "Extracting system configuration..."
    cd /
    sudo tar -xzf "$backup_file"
    
    # Reload systemd
    sudo systemctl daemon-reload
    
    # Restart relevant services
    sudo systemctl restart ufw 2>/dev/null || true
    sudo systemctl restart fail2ban 2>/dev/null || true
    
    # Start our service
    if start_service; then
        log_success "System configuration restoration completed successfully"
    else
        log_error "Service failed to start after system restoration"
        exit 1
    fi
}

interactive_restore() {
    echo ""
    log_info "Interactive Backup Restoration"
    echo "=============================="
    
    list_available_backups
    
    echo "Please enter the full path to the backup file you want to restore:"
    read -p "Backup file: " backup_file
    
    if [ ! -f "$backup_file" ]; then
        log_error "File not found: $backup_file"
        exit 1
    fi
    
    # Determine backup type from filename
    local backup_type=""
    if [[ "$backup_file" == *"full"* ]]; then
        backup_type="full"
    elif [[ "$backup_file" == *"config"* ]]; then
        backup_type="config"
    elif [[ "$backup_file" == *"system"* ]]; then
        backup_type="system"
    else
        echo ""
        log_warning "Could not determine backup type from filename."
        echo "Available types:"
        echo "1) Full restoration (complete project)"
        echo "2) Configuration only"
        echo "3) System configuration"
        read -p "Please select backup type (1-3): " type_choice
        
        case "$type_choice" in
            1) backup_type="full" ;;
            2) backup_type="config" ;;
            3) backup_type="system" ;;
            *) log_error "Invalid choice"; exit 1 ;;
        esac
    fi
    
    echo ""
    log_info "Backup type: $backup_type"
    log_info "Backup file: $backup_file"
    
    case "$backup_type" in
        "full")
            restore_full_backup "$backup_file"
            ;;
        "config")
            restore_config_backup "$backup_file"
            ;;
        "system")
            restore_system_backup "$backup_file"
            ;;
    esac
}

emergency_recovery() {
    log_info "Emergency Recovery Mode"
    echo "======================="
    
    log_warning "This will attempt to fix common issues automatically"
    
    # Check service status
    if systemctl is-active --quiet $SERVICE_NAME; then
        log_info "Service is currently running"
    else
        log_warning "Service is not running"
    fi
    
    # Stop service
    stop_service
    
    # Check for common issues
    log_info "Checking for common issues..."
    
    # Check configuration files
    if [ ! -f "$PROJECT_DIR/.env" ]; then
        log_error ".env file is missing!"
        if [ -f "$PROJECT_DIR/.env.example" ]; then
            log_info "Found .env.example, you may need to copy and configure it"
        fi
    fi
    
    if [ ! -f "$PROJECT_DIR/service_account.json" ]; then
        log_error "service_account.json is missing!"
    fi
    
    # Check virtual environment
    if [ ! -d "$PROJECT_DIR/venv" ]; then
        log_warning "Virtual environment missing. Recreating..."
        cd "$PROJECT_DIR"
        python3 -m venv venv
        source venv/bin/activate
        
        if [ -f "requirements-production.txt" ]; then
            pip install -r requirements-production.txt
        elif [ -f "requirements.txt" ]; then
            pip install -r requirements.txt
        fi
    fi
    
    # Check file permissions
    log_info "Fixing file permissions..."
    chown -R serebro-bot:serebro-bot "$PROJECT_DIR"
    chmod 600 "$PROJECT_DIR/.env" 2>/dev/null || true
    chmod 600 "$PROJECT_DIR/service_account.json" 2>/dev/null || true
    chmod +x "$PROJECT_DIR"/*.sh 2>/dev/null || true
    
    # Try to start service
    log_info "Attempting to start service..."
    if start_service; then
        log_success "Emergency recovery completed successfully"
    else
        log_error "Emergency recovery failed"
        log_info "Manual intervention may be required"
        log_info "Check logs: sudo journalctl -u $SERVICE_NAME -n 50"
    fi
}

show_status() {
    echo ""
    log_info "Current System Status"
    echo "===================="
    
    # Service status
    echo -e "\n${BLUE}Service Status:${NC}"
    systemctl status $SERVICE_NAME --no-pager || true
    
    # Recent logs
    echo -e "\n${BLUE}Recent Logs (last 10 lines):${NC}"
    sudo journalctl -u $SERVICE_NAME -n 10 --no-pager || true
    
    # File status
    echo -e "\n${BLUE}Configuration Files:${NC}"
    if [ -f "$PROJECT_DIR/.env" ]; then
        echo "✓ .env file exists"
    else
        echo "✗ .env file missing"
    fi
    
    if [ -f "$PROJECT_DIR/service_account.json" ]; then
        echo "✓ service_account.json exists"
    else
        echo "✗ service_account.json missing"
    fi
    
    # Virtual environment
    if [ -d "$PROJECT_DIR/venv" ]; then
        echo "✓ Virtual environment exists"
    else
        echo "✗ Virtual environment missing"
    fi
    
    # Backup availability
    echo -e "\n${BLUE}Available Backups:${NC}"
    if [ -d "$BACKUP_DIR" ] && [ "$(ls -A "$BACKUP_DIR" 2>/dev/null)" ]; then
        local backup_count=$(ls "$BACKUP_DIR"/serebro-bot-*.tar.gz 2>/dev/null | wc -l)
        echo "✓ $backup_count backup files available"
    else
        echo "✗ No backups available"
    fi
    
    echo ""
}

# =============================================================================
# MAIN EXECUTION
# =============================================================================

main() {
    local command="$1"
    local backup_file="$2"
    
    echo ""
    log_info "Serebro Bot Recovery Script for Beget VPS"
    echo "=========================================="
    
    case "$command" in
        "full")
            if [ -z "$backup_file" ]; then
                log_error "Backup file path required for full restoration"
                echo "Usage: $0 full /path/to/backup.tar.gz"
                exit 1
            fi
            restore_full_backup "$backup_file"
            ;;
        "config")
            if [ -z "$backup_file" ]; then
                log_error "Backup file path required for config restoration"
                echo "Usage: $0 config /path/to/backup.tar.gz"
                exit 1
            fi
            restore_config_backup "$backup_file"
            ;;
        "system")
            if [ -z "$backup_file" ]; then
                log_error "Backup file path required for system restoration"
                echo "Usage: $0 system /path/to/backup.tar.gz"
                exit 1
            fi
            restore_system_backup "$backup_file"
            ;;
        "interactive")
            interactive_restore
            ;;
        "emergency")
            emergency_recovery
            ;;
        "list")
            list_available_backups
            ;;
        "status")
            show_status
            ;;
        "help"|"--help"|"-h")
            echo ""
            echo "Usage: $0 [command] [backup_file]"
            echo ""
            echo "Commands:"
            echo "  full <file>      Restore complete project from backup"
            echo "  config <file>    Restore configuration files only"
            echo "  system <file>    Restore system configuration"
            echo "  interactive      Interactive restoration mode"
            echo "  emergency        Emergency recovery (auto-fix common issues)"
            echo "  list             List available backups"
            echo "  status           Show current system status"
            echo "  help             Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0 list                                    # List backups"
            echo "  $0 full /path/to/backup.tar.gz           # Full restore"
            echo "  $0 interactive                            # Interactive mode"
            echo "  $0 emergency                              # Emergency recovery"
            echo ""
            ;;
        "")
            log_info "No command specified, starting interactive mode..."
            interactive_restore
            ;;
        *)
            log_error "Unknown command: $command"
            echo "Use '$0 help' for usage information"
            exit 1
            ;;
    esac
    
    echo ""
}

# Check if running as correct user (except for system operations)
if [ "$(whoami)" != "serebro-bot" ] && [ "$1" != "system" ]; then
    log_warning "Switching to serebro-bot user..."
    exec sudo -u serebro-bot "$0" "$@"
fi

# Execute main function
main "$@"