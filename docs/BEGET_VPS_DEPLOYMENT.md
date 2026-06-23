# Beget VPS Deployment Guide - Serebro Telegram Bot

## 🎯 Overview

This guide provides step-by-step instructions for deploying the Serebro Telegram Bot on Beget VPS hosting, optimized for their infrastructure and resource constraints.

## 📋 Prerequisites

### Beget VPS Requirements
- **Minimum Plan**: VPS with 1GB RAM, 1 CPU core, 15GB SSD
- **Recommended**: VPS with 2GB+ RAM, 2 CPU cores, 30GB+ SSD
- **OS**: Ubuntu 20.04/22.04 LTS or Debian 11/12
- **Access**: SSH root access to the VPS

### Required Accounts & Services
- Telegram Bot Token (from @BotFather)
- Google Cloud Console account with Sheets API enabled
- Service Account JSON credentials
- Google Spreadsheet ID

## 🚀 Quick Deployment (Recommended)

### Step 1: Connect to Your Beget VPS

```bash
# Connect via SSH (replace with your VPS IP)
ssh root@your-beget-vps-ip

# Update system packages
apt update && apt upgrade -y
```

### Step 2: Automated Deployment

```bash
# Download and run the deployment script
curl -O https://raw.githubusercontent.com/your-repo/serebro-telegram-bot/main/deploy-beget.sh
chmod +x deploy-beget.sh
./deploy-beget.sh
```

### Step 3: Configure Environment

```bash
# Copy and edit environment file
cp .env.example .env
nano .env

# Upload your Google Service Account JSON
# (Use SCP, SFTP, or nano to create the file)
nano service_account.json
```

### Step 4: Start the Bot

```bash
# Start and enable the service
sudo systemctl start serebro-bot
sudo systemctl enable serebro-bot

# Check status
sudo systemctl status serebro-bot
```

## 🔧 Manual Deployment (Detailed)

### Step 1: System Preparation

```bash
# Update system and install dependencies
apt update && apt upgrade -y
apt install -y python3 python3-pip python3-venv git curl wget nano systemctl ufw fail2ban

# Create dedicated user for security
useradd -m -s /bin/bash serebro-bot
usermod -aG sudo serebro-bot

# Configure firewall
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable
```

### Step 2: Project Setup

```bash
# Switch to bot user
sudo su - serebro-bot

# Create project structure
mkdir -p /home/serebro-bot/serebro-telegram-bot
cd /home/serebro-bot/serebro-telegram-bot

# Clone or upload your project files
# Option 1: Git clone (if using version control)
git clone https://github.com/your-repo/serebro-telegram-bot.git .

# Option 2: Upload files manually via SCP/SFTP
# Then extract if needed
```

### Step 3: Python Environment Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements-production.txt
```

### Step 4: Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit configuration (see configuration section below)
nano .env

# Upload Google Service Account credentials
nano service_account.json
# Paste your JSON credentials content

# Set proper permissions
chmod 600 .env service_account.json
chown serebro-bot:serebro-bot .env service_account.json
```

### Step 5: Service Installation

```bash
# Copy systemd service file
sudo cp serebro-bot.service /etc/systemd/system/

# Reload systemd and enable service
sudo systemctl daemon-reload
sudo systemctl enable serebro-bot

# Start the service
sudo systemctl start serebro-bot

# Check status
sudo systemctl status serebro-bot
```

### Step 6: Monitoring Setup

```bash
# Make monitoring script executable
chmod +x monitor-beget.sh

# Add to crontab for automatic monitoring
crontab -e
# Add this line:
# */5 * * * * /home/serebro-bot/serebro-telegram-bot/monitor-beget.sh

# Test monitoring
./monitor-beget.sh status
```

## ⚙️ Configuration Guide

### Environment Variables (.env file)

```bash
# Essential Configuration
BOT_TOKEN=your_telegram_bot_token_here
ADMIN_CHAT_ID=your_admin_chat_id
GOOGLE_SPREADSHEET_ID=your_google_spreadsheet_id
GOOGLE_CREDENTIALS_FILE=service_account.json

# Beget VPS Optimizations
ENVIRONMENT=production
LOG_LEVEL=INFO
MAX_PHOTOS_PER_UPLOAD=10
MAX_VIDEOS_PER_UPLOAD=5
MAX_FILE_SIZE_MB=50

# Resource Management (adjust based on your VPS plan)
MEMORY_LIMIT_MB=400
PYTHON_OPTIMIZE_MEMORY=1
MALLOC_ARENA_MAX=2
```

### Google Sheets Setup

1. **Create Google Cloud Project**:
   - Go to [Google Cloud Console](https://console.cloud.google.com)
   - Create new project "serebro-bot"
   - Enable Google Sheets API

2. **Create Service Account**:
   - Navigate to IAM & Admin > Service Accounts
   - Create new service account
   - Download JSON credentials
   - Save as `service_account.json`

3. **Prepare Google Spreadsheet**:
   - Create new Google Spreadsheet
   - Share with service account email (from JSON)
   - Copy spreadsheet ID from URL
   - Set up required columns (see project documentation)

## 🐳 Docker Deployment (Alternative)

If you prefer Docker deployment on Beget VPS:

### Step 1: Install Docker

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Add user to docker group
usermod -aG docker serebro-bot
```

### Step 2: Deploy with Docker Compose

```bash
# Switch to bot user
sudo su - serebro-bot
cd /home/serebro-bot/serebro-telegram-bot

# Build and start containers
docker-compose up -d

# Check container status
docker-compose ps
docker-compose logs -f serebro-bot
```

## 📊 Resource Optimization for Beget VPS

### Memory Optimization

```bash
# Add to .env file for memory optimization
PYTHON_OPTIMIZE_MEMORY=1
MALLOC_ARENA_MAX=2

# Monitor memory usage
./monitor-beget.sh monitor
```

### CPU Optimization

```bash
# Set CPU limits in systemd service
# Already configured in serebro-bot.service:
# CPUQuota=50%

# Monitor CPU usage
top -p $(pgrep -f "main.py")
```

### Disk Space Management

```bash
# Setup log rotation
sudo nano /etc/logrotate.d/serebro-bot

# Add this content:
/home/serebro-bot/serebro-telegram-bot/logs/*.log {
    daily
    missingok
    rotate 7
    compress
    delaycompress
    notifempty
    create 0644 serebro-bot serebro-bot
    postrotate
        systemctl reload serebro-bot || true
    endscript
}
```

## 🛡️ Security Best Practices

### File Permissions

```bash
# Set secure permissions
chmod 700 /home/serebro-bot/serebro-telegram-bot
chmod 600 .env service_account.json
chmod 644 *.py
chmod +x *.sh
```

### Firewall Configuration

```bash
# Basic UFW setup (already in deployment script)
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable
```

### Fail2Ban Setup

```bash
# Install and configure Fail2Ban
sudo apt install fail2ban

# Create jail configuration
sudo nano /etc/fail2ban/jail.local

# Add content:
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 3

[sshd]
enabled = true
port = ssh
logpath = /var/log/auth.log
```

## 📈 Monitoring and Maintenance

### Service Management Commands

```bash
# Check service status
sudo systemctl status serebro-bot

# Start/stop/restart service
sudo systemctl start serebro-bot
sudo systemctl stop serebro-bot
sudo systemctl restart serebro-bot

# View logs
sudo journalctl -u serebro-bot -f
sudo journalctl -u serebro-bot -n 50
```

### Log Management

```bash
# View bot logs
tail -f logs/serebro_bot.log

# View monitoring logs
tail -f logs/monitor.log

# Generate status report
./monitor-beget.sh report
```

### Backup Procedures

```bash
# Create manual backup
./backup-beget.sh

# Automated backup (add to crontab)
0 2 * * * /home/serebro-bot/serebro-telegram-bot/backup-beget.sh
```

## 🚨 Troubleshooting

### Common Issues

1. **Bot Not Starting**:
   ```bash
   # Check configuration
   python3 -c "from config.settings import settings; settings.validate()"
   
   # Check logs
   sudo journalctl -u serebro-bot -n 50
   ```

2. **Memory Issues**:
   ```bash
   # Check memory usage
   ./monitor-beget.sh monitor
   
   # Restart service
   sudo systemctl restart serebro-bot
   ```

3. **Google Sheets Connection**:
   ```bash
   # Test credentials
   python3 -c "
   from services.google_sheets import GoogleSheetsService
   import asyncio
   async def test():
       service = GoogleSheetsService()
       await service.initialize()
       print('Google Sheets connection successful')
   asyncio.run(test())
   "
   ```

4. **Telegram API Issues**:
   ```bash
   # Test bot token
   curl "https://api.telegram.org/bot$BOT_TOKEN/getMe"
   ```

### Performance Optimization

1. **Monitor Resource Usage**:
   ```bash
   # Real-time monitoring
   htop
   iotop
   nethogs
   ```

2. **Optimize Python**:
   ```bash
   # Add to .env
   PYTHONOPTIMIZE=1
   PYTHONDONTWRITEBYTECODE=1
   ```

3. **Database Optimization**:
   ```bash
   # For Google Sheets, limit API calls
   # Implement caching if needed
   ```

## 📞 Support and Maintenance

### Regular Maintenance Tasks

1. **Weekly**:
   - Check service status
   - Review logs for errors
   - Monitor resource usage

2. **Monthly**:
   - Update system packages
   - Update Python dependencies
   - Backup configuration

3. **Quarterly**:
   - Security audit
   - Performance review
   - Capacity planning

### Emergency Procedures

1. **Service Failure**:
   ```bash
   # Quick restart
   sudo systemctl restart serebro-bot
   
   # If restart fails, check logs
   sudo journalctl -u serebro-bot -n 100
   ```

2. **High Resource Usage**:
   ```bash
   # Identify resource hogs
   top -o %CPU
   top -o %MEM
   
   # Restart if necessary
   sudo systemctl restart serebro-bot
   ```

3. **Recovery from Backup**:
   ```bash
   # List available backups
   ls -la /home/serebro-bot/backups/
   
   # Restore from backup
   ./restore-beget.sh backup_file_name.tar.gz
   ```

## 🎉 Deployment Checklist

- [ ] Beget VPS provisioned and accessible
- [ ] System updated and dependencies installed
- [ ] Bot user created with proper permissions
- [ ] Project files uploaded and configured
- [ ] Environment variables configured (.env)
- [ ] Google Service Account JSON uploaded
- [ ] Python virtual environment created
- [ ] Dependencies installed
- [ ] Systemd service configured and enabled
- [ ] Firewall configured (UFW)
- [ ] Monitoring script setup and scheduled
- [ ] Bot tested and responding to commands
- [ ] Backup procedures implemented
- [ ] Documentation reviewed and team trained

## 📝 Notes for Beget VPS

- **Resource Limits**: Be mindful of your VPS plan limits
- **Network**: Beget VPS has good connectivity to both Telegram and Google APIs
- **Support**: Beget provides 24/7 technical support in Russian
- **Backup**: Beget offers automatic backup services (consider enabling)
- **Monitoring**: Use Beget's built-in monitoring tools alongside custom monitoring
- **SSL**: Consider using Let's Encrypt for SSL if setting up webhook mode

For additional support, consult Beget's documentation or contact their technical support team.
