#!/bin/bash

# Serebro Telegram Bot - Beget VPS Monitoring Script
# Optimized for resource-constrained VPS environment

# =============================================================================
# CONFIGURATION
# =============================================================================

SERVICE_NAME="serebro-bot"
PROJECT_DIR="/home/serebro-bot/serebro-telegram-bot"
LOG_FILE="$PROJECT_DIR/logs/monitor.log"
BOT_LOG_FILE="$PROJECT_DIR/logs/serebro_bot.log"
MEMORY_THRESHOLD_MB=400  # Alert if memory usage exceeds 400MB
CPU_THRESHOLD=80         # Alert if CPU usage exceeds 80%
DISK_THRESHOLD=85        # Alert if disk usage exceeds 85%

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

send_alert() {
    local level="$1"
    local message="$2"
    log_message "[$level] $message"
    
    # You can add notification logic here (Telegram, email, webhook)
    # Example: Send to admin via Telegram bot API
    # curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" \
    #      -d chat_id="$ADMIN_CHAT_ID" \
    #      -d text="🚨 [$level] Serebro Bot Alert: $message"
}

# =============================================================================
# MONITORING FUNCTIONS
# =============================================================================

check_service_status() {
    if systemctl is-active --quiet $SERVICE_NAME; then
        log_message "Service $SERVICE_NAME is running"
        return 0
    else
        send_alert "CRITICAL" "Service $SERVICE_NAME is NOT running"
        return 1
    fi
}

check_memory_usage() {
    # Get memory usage of the bot process
    local memory_mb=$(ps -o pid,ppid,cmd,%mem -C python3 2>/dev/null | \
                     grep "main.py" | \
                     awk '{print $4}' | \
                     head -1)
    
    if [ ! -z "$memory_mb" ]; then
        # Convert percentage to MB (assuming total RAM, adjust for your VPS)
        local total_ram_mb=1024  # Adjust based on your Beget VPS plan
        local actual_mb=$(echo "$memory_mb * $total_ram_mb / 100" | bc -l 2>/dev/null || echo "0")
        
        log_message "Memory usage: ${memory_mb}% (~${actual_mb}MB)"
        
        if (( $(echo "$actual_mb > $MEMORY_THRESHOLD_MB" | bc -l 2>/dev/null || echo "0") )); then
            send_alert "WARNING" "High memory usage: ${memory_mb}% (~${actual_mb}MB)"
        fi
    else
        send_alert "WARNING" "Could not determine memory usage - bot process not found"
    fi
}

check_cpu_usage() {
    local cpu_usage=$(ps -o pid,ppid,cmd,%cpu -C python3 2>/dev/null | \
                     grep "main.py" | \
                     awk '{print $4}' | \
                     head -1)
    
    if [ ! -z "$cpu_usage" ]; then
        log_message "CPU usage: ${cpu_usage}%"
        
        if (( $(echo "$cpu_usage > $CPU_THRESHOLD" | bc -l 2>/dev/null || echo "0") )); then
            send_alert "WARNING" "High CPU usage: ${cpu_usage}%"
        fi
    else
        log_message "Could not determine CPU usage"
    fi
}

check_disk_usage() {
    local disk_usage=$(df "$PROJECT_DIR" | awk 'NR==2 {gsub(/%/,"",$5); print $5}')
    
    if [ ! -z "$disk_usage" ]; then
        log_message "Disk usage: ${disk_usage}%"
        
        if [ "$disk_usage" -gt "$DISK_THRESHOLD" ]; then
            send_alert "WARNING" "High disk usage: ${disk_usage}%"
        fi
    fi
}

check_log_errors() {
    if [ -f "$BOT_LOG_FILE" ]; then
        # Check for errors in the last 5 minutes
        local recent_errors=$(grep "$(date -d '5 minutes ago' '+%Y-%m-%d %H:%M')" "$BOT_LOG_FILE" 2>/dev/null | \
                             grep -i "error\|exception\|critical" | \
                             wc -l)
        
        if [ "$recent_errors" -gt 0 ]; then
            send_alert "ERROR" "$recent_errors errors found in the last 5 minutes"
        fi
        
        log_message "Recent errors checked: $recent_errors found"
    fi
}

check_network_connectivity() {
    # Test connection to Telegram API
    if ! curl -s --connect-timeout 10 --max-time 20 https://api.telegram.org > /dev/null; then
        send_alert "WARNING" "Cannot reach Telegram API"
        return 1
    fi
    
    # Test connection to Google Sheets API
    if ! curl -s --connect-timeout 10 --max-time 20 https://sheets.googleapis.com > /dev/null; then
        send_alert "WARNING" "Cannot reach Google Sheets API"
        return 1
    fi
    
    log_message "Network connectivity check passed"
    return 0
}

restart_service_if_needed() {
    if ! check_service_status; then
        log_message "Attempting to restart $SERVICE_NAME"
        
        if systemctl restart $SERVICE_NAME; then
            sleep 10
            if systemctl is-active --quiet $SERVICE_NAME; then
                send_alert "INFO" "Service $SERVICE_NAME restarted successfully"
            else
                send_alert "CRITICAL" "Failed to restart $SERVICE_NAME after attempt"
            fi
        else
            send_alert "CRITICAL" "Failed to execute restart command for $SERVICE_NAME"
        fi
    fi
}

cleanup_old_logs() {
    # Clean up old log files (keep last 7 days)
    find "$PROJECT_DIR/logs" -name "*.log" -mtime +7 -delete 2>/dev/null || true
    
    # Rotate monitor log if it gets too large (>50MB)
    if [ -f "$LOG_FILE" ] && [ $(stat -f%z "$LOG_FILE" 2>/dev/null || stat -c%s "$LOG_FILE" 2>/dev/null || echo 0) -gt 52428800 ]; then
        mv "$LOG_FILE" "${LOG_FILE}.old"
        touch "$LOG_FILE"
        log_message "Monitor log rotated"
    fi
}

generate_status_report() {
    local report_file="$PROJECT_DIR/logs/status_report_$(date +%Y%m%d_%H%M).txt"
    
    {
        echo "Serebro Bot Status Report - $(date)"
        echo "=================================================="
        echo ""
        echo "Service Status:"
        systemctl status $SERVICE_NAME --no-pager || echo "Service status check failed"
        echo ""
        echo "Resource Usage:"
        echo "Memory: $(free -h | awk 'NR==2{printf "%.1f%%", $3*100/$2 }')"
        echo "Disk: $(df -h "$PROJECT_DIR" | awk 'NR==2{print $5}')"
        echo "Load: $(uptime | awk -F'load average:' '{print $2}')"
        echo ""
        echo "Recent Log Entries:"
        tail -20 "$BOT_LOG_FILE" 2>/dev/null || echo "No bot logs available"
        echo ""
        echo "Network Connectivity:"
        if check_network_connectivity; then
            echo "✓ All external services reachable"
        else
            echo "✗ Some external services unreachable"
        fi
    } > "$report_file"
    
    log_message "Status report generated: $report_file"
}

# =============================================================================
# MAIN MONITORING FUNCTION
# =============================================================================

run_monitoring_check() {
    # Create logs directory if it doesn't exist
    mkdir -p "$(dirname "$LOG_FILE")"
    
    log_message "=== Monitoring check started ==="
    
    # Run all checks
    check_service_status
    check_memory_usage
    check_cpu_usage
    check_disk_usage
    check_log_errors
    check_network_connectivity
    
    # Restart service if needed
    restart_service_if_needed
    
    # Cleanup tasks
    cleanup_old_logs
    
    log_message "=== Monitoring check completed ==="
}

# =============================================================================
# SCRIPT EXECUTION
# =============================================================================

case "${1:-monitor}" in
    "monitor")
        run_monitoring_check
        ;;
    "report")
        generate_status_report
        echo "Status report generated in $PROJECT_DIR/logs/"
        ;;
    "status")
        echo "Serebro Bot Quick Status:"
        echo "========================="
        systemctl status $SERVICE_NAME --no-pager
        ;;
    "help"|"--help"|"-h")
        echo "Serebro Bot Monitoring Script for Beget VPS"
        echo ""
        echo "Usage: $0 [command]"
        echo ""
        echo "Commands:"
        echo "  monitor   Run monitoring checks (default)"
        echo "  report    Generate detailed status report"
        echo "  status    Show quick service status"
        echo "  help      Show this help message"
        echo ""
        echo "This script is typically run via cron every 5 minutes:"
        echo "  */5 * * * * $PROJECT_DIR/monitor-beget.sh"
        ;;
    *)
        echo "Unknown command: $1"
        echo "Use '$0 help' for usage information"
        exit 1
        ;;
esac