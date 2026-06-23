# Docker Deployment Guide - Serebro Telegram Bot

## 🐳 Overview

This guide covers Docker-based deployment of the Serebro Telegram Bot, optimized for Beget VPS and other hosting environments. Docker provides consistency, easier deployment, and better resource management.

## 📋 Prerequisites

### System Requirements
- Docker Engine 20.10+
- Docker Compose 2.0+
- 1GB+ RAM available for containers
- 2GB+ disk space for images and data

### Required Files
- `.env` file with configuration
- `service_account.json` with Google credentials
- Project source code

## 🚀 Quick Start

### 1. Prepare Environment

```bash
# Clone/upload project files
cd /home/serebro-bot/serebro-telegram-bot

# Copy environment template
cp .env.example .env
nano .env  # Configure your settings

# Ensure service account JSON is present
ls -la service_account.json
```

### 2. Build and Deploy

```bash
# Build the image
docker-compose build

# Start the service
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs -f serebro-bot
```

## 🔧 Docker Configuration Details

### Dockerfile Explanation

The multi-stage Dockerfile is optimized for production:

```dockerfile
# Build stage - installs dependencies
FROM python:3.11-slim as builder
# ... dependency installation

# Production stage - minimal runtime
FROM python:3.11-slim as production
# ... runtime setup with non-root user
```

**Key Features:**
- Multi-stage build reduces final image size
- Non-root user for security
- Health checks for monitoring
- Optimized for memory-constrained environments

### Docker Compose Configuration

```yaml
services:
  serebro-bot:
    # Resource limits for VPS
    deploy:
      resources:
        limits:
          memory: 512M      # Adjust based on VPS
          cpus: '0.5'       # Half CPU core
        reservations:
          memory: 256M
          cpus: '0.25'
```

## 📊 Resource Management

### Memory Optimization

```yaml
# In docker-compose.yml
environment:
  - PYTHONOPTIMIZE=1
  - PYTHONDONTWRITEBYTECODE=1
  - MALLOC_ARENA_MAX=2
```

### CPU Limits

```yaml
# Adjust based on your VPS plan
deploy:
  resources:
    limits:
      cpus: '0.5'    # 1-core VPS = 0.5 for bot
      memory: 512M   # 1GB VPS = 512M for bot
```

## 🔍 Container Management

### Basic Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart specific service
docker-compose restart serebro-bot

# View logs
docker-compose logs -f serebro-bot
docker-compose logs --tail=50 serebro-bot

# Execute commands in container
docker-compose exec serebro-bot /bin/bash

# Check resource usage
docker stats serebro-bot
```

### Health Monitoring

```bash
# Check container health
docker-compose ps

# Inspect health status
docker inspect serebro-telegram-bot | grep Health -A 10

# Manual health check
docker-compose exec serebro-bot python -c "import sys; sys.exit(0)"
```

## 🔧 Advanced Configuration

### Environment Variables

Create production `.env` file:

```bash
# Core configuration
BOT_TOKEN=your_bot_token_here
ADMIN_CHAT_ID=your_admin_chat_id
GOOGLE_SPREADSHEET_ID=your_spreadsheet_id

# Docker-specific optimizations
ENVIRONMENT=production
LOG_LEVEL=INFO
PYTHONUNBUFFERED=1
PYTHONOPTIMIZE=1

# Resource management
MEMORY_LIMIT_MB=400
```

### Volume Mounts

```yaml
volumes:
  # Persistent logs
  - ./logs:/app/logs:rw
  
  # Read-only configuration
  - ./service_account.json:/app/service_account.json:ro
  - ./config:/app/config:ro
  
  # Named volume for data
  - bot_data:/app/data
```

### Network Configuration

```yaml
networks:
  serebro-network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.20.0.0/16
```

## 📈 Monitoring and Logging

### Container Monitoring

```bash
# Monitor resource usage
docker stats --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.BlockIO}}"

# Check container processes
docker-compose top serebro-bot

# Monitor logs in real-time
docker-compose logs -f --tail=100 serebro-bot
```

### Log Management

```yaml
# In docker-compose.yml
logging:
  driver: "json-file"
  options:
    max-size: "50m"
    max-file: "3"
    compress: "true"
```

### Custom Monitoring Script

```bash
#!/bin/bash
# docker-monitor.sh

SERVICE_NAME="serebro-telegram-bot"

# Check if container is running
if docker ps --format "{{.Names}}" | grep -q "^${SERVICE_NAME}$"; then
    echo "✓ Container is running"
    
    # Check health status
    HEALTH=$(docker inspect $SERVICE_NAME --format='{{.State.Health.Status}}' 2>/dev/null)
    echo "Health: $HEALTH"
    
    # Show resource usage
    docker stats --no-stream --format "CPU: {{.CPUPerc}}, Memory: {{.MemUsage}}" $SERVICE_NAME
else
    echo "✗ Container is not running"
    echo "Attempting to restart..."
    docker-compose restart serebro-bot
fi
```

## 🛡️ Security Configuration

### Container Security

```yaml
# In docker-compose.yml
security_opt:
  - no-new-privileges:true

# Read-only root filesystem
read_only: true
tmpfs:
  - /tmp:size=100M,noexec,nosuid,nodev

# User namespace
user: "1000:1000"  # serebro-bot user
```

### Network Security

```bash
# Limit container network access if needed
# Add to docker-compose.yml:
networks:
  default:
    external: false
```

## 🔄 Backup and Recovery

### Container Data Backup

```bash
#!/bin/bash
# docker-backup.sh

PROJECT_DIR="/home/serebro-bot/serebro-telegram-bot"
BACKUP_DIR="/home/serebro-bot/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Stop containers
docker-compose down

# Backup volumes and configuration
tar -czf "$BACKUP_DIR/docker-backup-$TIMESTAMP.tar.gz" \
    -C "$PROJECT_DIR" \
    .env \
    service_account.json \
    docker-compose.yml \
    logs/ \
    data/

# Backup Docker images
docker save serebro-bot:latest | gzip > "$BACKUP_DIR/serebro-bot-image-$TIMESTAMP.tar.gz"

# Restart containers
docker-compose up -d

echo "Backup completed: docker-backup-$TIMESTAMP.tar.gz"
```

### Recovery Process

```bash
#!/bin/bash
# docker-restore.sh

BACKUP_FILE="$1"

if [ -z "$BACKUP_FILE" ]; then
    echo "Usage: $0 <backup_file>"
    exit 1
fi

# Stop containers
docker-compose down

# Restore files
tar -xzf "$BACKUP_FILE" -C /home/serebro-bot/serebro-telegram-bot/

# Rebuild and start
docker-compose build
docker-compose up -d

echo "Restore completed"
```

## 🚀 Deployment Strategies

### Rolling Updates

```bash
# Update with zero downtime
docker-compose pull
docker-compose up -d --no-deps serebro-bot
```

### Blue-Green Deployment

```bash
# Create new version
docker-compose -f docker-compose.blue.yml up -d

# Test new version
# ... testing ...

# Switch to new version
docker-compose -f docker-compose.yml down
docker-compose -f docker-compose.blue.yml up -d
```

## 🐞 Troubleshooting

### Common Issues

1. **Container Won't Start**
   ```bash
   # Check logs
   docker-compose logs serebro-bot
   
   # Check configuration
   docker-compose config
   
   # Verify environment file
   cat .env
   ```

2. **High Memory Usage**
   ```bash
   # Check memory stats
   docker stats serebro-bot
   
   # Adjust limits in docker-compose.yml
   # Add swap if needed (not recommended for production)
   ```

3. **Permission Issues**
   ```bash
   # Fix volume permissions
   sudo chown -R 1000:1000 ./logs ./data
   
   # Check service account file
   ls -la service_account.json
   ```

4. **Network Issues**
   ```bash
   # Test network connectivity
   docker-compose exec serebro-bot ping google.com
   
   # Check container networking
   docker network ls
   docker network inspect serebro-telegram-bot_serebro-network
   ```

### Debug Mode

```bash
# Run container interactively for debugging
docker-compose run --rm serebro-bot /bin/bash

# Or override command
docker-compose run --rm serebro-bot python -c "
from config.settings import settings
settings.validate()
print('Configuration OK')
"
```

## 📊 Performance Optimization

### Image Optimization

```dockerfile
# Multi-stage build
FROM python:3.11-slim as builder
# Install build dependencies
FROM python:3.11-slim as production
# Copy only runtime artifacts
```

### Runtime Optimization

```yaml
environment:
  # Python optimizations
  - PYTHONOPTIMIZE=1
  - PYTHONDONTWRITEBYTECODE=1
  - PYTHONUNBUFFERED=1
  
  # Memory management
  - MALLOC_ARENA_MAX=2
  - MALLOC_MMAP_THRESHOLD_=131072
```

## 🔄 CI/CD Integration

### GitHub Actions Example

```yaml
name: Deploy to Beget VPS

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to VPS
      run: |
        scp docker-compose.yml user@vps:/path/to/project/
        ssh user@vps "cd /path/to/project && docker-compose pull && docker-compose up -d"
```

### Automated Backups

```bash
# Add to crontab
0 2 * * * /home/serebro-bot/serebro-telegram-bot/docker-backup.sh
```

## 📋 Deployment Checklist

- [ ] Docker and Docker Compose installed
- [ ] Project files uploaded to VPS
- [ ] `.env` file configured
- [ ] `service_account.json` uploaded
- [ ] Resource limits set appropriately
- [ ] Container health checks working
- [ ] Monitoring configured
- [ ] Backup strategy implemented
- [ ] Log rotation configured
- [ ] Security settings applied
- [ ] Bot tested and functional

## 🔗 Useful Commands Reference

```bash
# Container Management
docker-compose up -d                 # Start in background
docker-compose down                  # Stop and remove containers
docker-compose restart serebro-bot   # Restart specific service
docker-compose pull                  # Update images

# Monitoring
docker-compose ps                    # List containers
docker-compose logs -f serebro-bot   # Follow logs
docker stats serebro-bot             # Resource usage

# Debugging
docker-compose exec serebro-bot bash # Access container shell
docker-compose run --rm serebro-bot python main.py  # Run manually

# Maintenance
docker system prune                  # Clean up unused resources
docker-compose build --no-cache      # Rebuild images
docker volume ls                     # List volumes
```

This Docker deployment provides a robust, scalable solution for running the Serebro Telegram Bot with proper resource management and security configurations suitable for Beget VPS hosting.
