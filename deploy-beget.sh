#!/bin/bash

# Serebro Telegram Bot - Beget VPS Deployment Script
# Optimized for Beget VPS hosting environment

set -e  # Exit on any error

# =============================================================================
# CONFIGURATION
# =============================================================================

PROJECT_NAME="serebro-telegram-bot"
PROJECT_DIR="/home/serebro-bot/${PROJECT_NAME}"
SERVICE_NAME="serebro-bot"
BACKUP_DIR="/home/serebro-bot/backups"
VENV_DIR="${PROJECT_DIR}/venv"
USER_NAME="serebro-bot"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

check_command() {
    if ! command -v $1 &> /dev/null; then
        log_error "$1 is not installed"
        exit 1
    fi
}

check_file() {
    if [ ! -f "$1" ]; then
        log_error "Required file not found: $1"
        exit 1
    fi
}

check_user() {
    if [ "$EUID" -eq 0 ]; then
        log_error "Do not run this script as root"
        exit 1
    fi
}

# =============================================================================
# MAIN DEPLOYMENT FUNCTION
# =============================================================================

deploy_bot() {
    log_info "Starting Serebro Bot deployment on Beget VPS..."
    
    # Pre-deployment checks
    log_info "Running pre-deployment checks..."
    check_user
    check_command "python3"
    check_command "pip3"
    check_command "systemctl"
    
    # Check if running on the correct user
    if [ "$(whoami)" != "$USER_NAME" ]; then
        log_warning "Not running as $USER_NAME user. Switching..."
        exec sudo -u $USER_NAME "$0" "$@"
    fi
    
    # Create project structure
    log_info "Creating project structure..."
    mkdir -p "$PROJECT_DIR"/{logs,data,config}
    mkdir -p "$BACKUP_DIR"
    
    # Create backup of existing installation
    if [ -d "$PROJECT_DIR" ] && [ "$(ls -A $PROJECT_DIR)" ]; then
        log_info "Creating backup of existing installation..."
        BACKUP_FILE="$BACKUP_DIR/serebro-bot-backup-$(date +%Y%m%d_%H%M%S).tar.gz"
        tar -czf "$BACKUP_FILE" -C "$PROJECT_DIR" . 2>/dev/null || true
        log_success "Backup created: $BACKUP_FILE"
    fi
    
    # Setup Python virtual environment
    log_info "Setting up Python virtual environment..."
    cd "$PROJECT_DIR"
    
    if [ ! -d "$VENV_DIR" ]; then
        python3 -m venv "$VENV_DIR"
        log_success "Virtual environment created"
    fi
    
    source "$VENV_DIR/bin/activate"
    
    # Upgrade pip
    log_info "Upgrading pip..."
    pip install --upgrade pip
    
    # Install dependencies
    log_info "Installing Python dependencies..."
    if [ -f "requirements-production.txt" ]; then
        pip install -r requirements-production.txt
    elif [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
    else
        log_error "No requirements file found!"
        exit 1
    fi
    
    log_success "Dependencies installed successfully"
    
    # Check configuration files
    log_info "Checking configuration files..."
    check_file "$PROJECT_DIR/.env"
    check_file "$PROJECT_DIR/service_account.json"
    
    # Set proper permissions
    log_info "Setting file permissions..."
    chown -R $USER_NAME:$USER_NAME "$PROJECT_DIR"
    chmod 600 "$PROJECT_DIR/.env"
    chmod 600 "$PROJECT_DIR/service_account.json"
    chmod +x "$PROJECT_DIR"/*.sh 2>/dev/null || true
    
    # Test bot configuration
    log_info "Testing bot configuration..."
    if python3 -c "
import sys
sys.path.append('.')
from config.settings import settings
try:
    settings.validate()
    print('Configuration validation successful')
except Exception as e:
    print(f'Configuration error: {e}')
    sys.exit(1)
"; then
        log_success "Configuration test passed"
    else
        log_error "Configuration test failed"
        exit 1
    fi
    
    # Setup systemd service
    log_info "Setting up systemd service..."
    if [ -f "serebro-bot.service" ]; then
        sudo cp serebro-bot.service /etc/systemd/system/
        sudo systemctl daemon-reload
        sudo systemctl enable $SERVICE_NAME
        log_success "Systemd service configured"
    else
        log_warning "serebro-bot.service file not found, skipping systemd setup"
    fi
    
    # Start the service
    log_info "Starting bot service..."
    sudo systemctl stop $SERVICE_NAME 2>/dev/null || true
    sleep 2
    sudo systemctl start $SERVICE_NAME
    
    # Wait and check service status
    sleep 5
    if sudo systemctl is-active --quiet $SERVICE_NAME; then
        log_success "Bot service started successfully"
    else
        log_error "Failed to start bot service"
        log_info "Check service status: sudo systemctl status $SERVICE_NAME"
        log_info "Check logs: sudo journalctl -u $SERVICE_NAME -n 20"
        exit 1
    fi
    
    # Setup monitoring cron jobs
    log_info "Setting up monitoring cron jobs..."
    if [ -f "monitor-beget.sh" ]; then
        chmod +x monitor-beget.sh
        # Add to crontab if not already present
        (crontab -l 2>/dev/null | grep -v "monitor-beget.sh"; echo "*/5 * * * * $PROJECT_DIR/monitor-beget.sh") | crontab -
        log_success "Monitoring cron job added"
    fi
    
    # Final status check
    log_info "Final deployment verification..."
    
    echo ""
    echo "==================================================================="
    log_success "DEPLOYMENT COMPLETED SUCCESSFULLY!"
    echo "==================================================================="
    echo ""
    echo -e "${BLUE}Service Status:${NC}"
    sudo systemctl status $SERVICE_NAME --no-pager -l
    echo ""
    echo -e "${BLUE}Useful Commands:${NC}"
    echo "  Check service status:    sudo systemctl status $SERVICE_NAME"
    echo "  View live logs:          sudo journalctl -u $SERVICE_NAME -f"
    echo "  Restart service:         sudo systemctl restart $SERVICE_NAME"
    echo "  Stop service:            sudo systemctl stop $SERVICE_NAME"
    echo ""
    echo -e "${BLUE}File Locations:${NC}"
    echo "  Project directory:       $PROJECT_DIR"
    echo "  Logs directory:          $PROJECT_DIR/logs"
    echo "  Backups directory:       $BACKUP_DIR"
    echo "  Service file:            /etc/systemd/system/serebro-bot.service"
    echo ""
    echo -e "${BLUE}Next Steps:${NC}"
    echo "  1. Test bot functionality by sending /start to your bot"
    echo "  2. Monitor logs for any errors"
    echo "  3. Set up regular backups"
    echo "  4. Configure monitoring alerts"
    echo ""
}

# =============================================================================
# SCRIPT EXECUTION
# =============================================================================

case "${1:-deploy}" in
    "deploy")
        deploy_bot
        ;;
    "help"|"--help"|"-h")
        echo "Serebro Bot Beget VPS Deployment Script"
        echo ""
        echo "Usage: $0 [command]"
        echo ""
        echo "Commands:"
        echo "  deploy    Deploy the bot (default)"
        echo "  help      Show this help message"
        echo ""
        echo "Prerequisites:"
        echo "  1. User 'serebro-bot' should exist"
        echo "  2. .env file should be configured"
        echo "  3. service_account.json should be present"
        echo "  4. Bot should be run from project directory"
        ;;
    *)
        log_error "Unknown command: $1"
        echo "Use '$0 help' for usage information"
        exit 1
        ;;
esac