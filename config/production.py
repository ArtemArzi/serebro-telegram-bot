"""
Production configuration for Serebro Telegram Bot
Optimized for Beget VPS deployment
"""

import os
import logging
from typing import Dict, Any
from pathlib import Path

class ProductionConfig:
    """Production-specific configuration settings"""
    
    # ==========================================================================
    # ENVIRONMENT SETTINGS
    # ==========================================================================
    
    ENVIRONMENT = "production"
    DEBUG = False
    TESTING = False
    
    # ==========================================================================
    # LOGGING CONFIGURATION
    # ==========================================================================
    
    @staticmethod
    def get_logging_config() -> Dict[str, Any]:
        """Get production logging configuration"""
        log_dir = Path("/home/serebro-bot/serebro-telegram-bot/logs")
        log_dir.mkdir(exist_ok=True)
        
        return {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "detailed": {
                    "format": "%(asctime)s - %(name)s - %(levelname)s - %(module)s:%(lineno)d - %(message)s",
                    "datefmt": "%Y-%m-%d %H:%M:%S"
                },
                "simple": {
                    "format": "%(levelname)s - %(message)s"
                },
                "json": {
                    "format": '{"time": "%(asctime)s", "level": "%(levelname)s", "module": "%(module)s", "line": %(lineno)d, "message": "%(message)s"}'
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "level": "INFO",
                    "formatter": "simple",
                    "stream": "ext://sys.stdout"
                },
                "file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "level": "INFO",
                    "formatter": "detailed",
                    "filename": str(log_dir / "serebro_bot.log"),
                    "maxBytes": 10485760,  # 10MB
                    "backupCount": 5,
                    "encoding": "utf8"
                },
                "error_file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "level": "ERROR",
                    "formatter": "detailed",
                    "filename": str(log_dir / "error.log"),
                    "maxBytes": 10485760,  # 10MB
                    "backupCount": 3,
                    "encoding": "utf8"
                },
                "performance_file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "level": "INFO",
                    "formatter": "json",
                    "filename": str(log_dir / "performance.log"),
                    "maxBytes": 5242880,   # 5MB
                    "backupCount": 2,
                    "encoding": "utf8"
                }
            },
            "loggers": {
                "serebro_bot": {
                    "level": "INFO",
                    "handlers": ["console", "file", "error_file"],
                    "propagate": False
                },
                "aiogram": {
                    "level": "WARNING",
                    "handlers": ["file"],
                    "propagate": False
                },
                "aiohttp": {
                    "level": "WARNING",
                    "handlers": ["file"],
                    "propagate": False
                },
                "google": {
                    "level": "WARNING",
                    "handlers": ["file"],
                    "propagate": False
                },
                "performance": {
                    "level": "INFO",
                    "handlers": ["performance_file"],
                    "propagate": False
                }
            },
            "root": {
                "level": "WARNING",
                "handlers": ["file"]
            }
        }
    
    # ==========================================================================
    # SECURITY SETTINGS
    # ==========================================================================
    
    # Rate limiting
    RATE_LIMIT_ENABLED = True
    MAX_REQUESTS_PER_MINUTE = 30
    MAX_REQUESTS_PER_HOUR = 300
    MAX_REQUESTS_PER_DAY = 1000
    
    # Session management
    SESSION_TIMEOUT = 3600  # 1 hour
    
    # File upload limits
    MAX_FILE_SIZE_MB = 50
    ALLOWED_FILE_TYPES = ["image/jpeg", "image/png", "video/mp4", "video/quicktime"]
    
    # Security headers
    SECURITY_HEADERS = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block"
    }
    
    # ==========================================================================
    # PERFORMANCE SETTINGS
    # ==========================================================================
    
    # Memory optimization for VPS
    MEMORY_OPTIMIZATION = {
        "PYTHONOPTIMIZE": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "MALLOC_ARENA_MAX": "2",
        "MALLOC_MMAP_THRESHOLD_": "131072"
    }
    
    # Connection pooling
    CONNECTION_POOL_SIZE = 10
    CONNECTION_TIMEOUT = 30
    
    # Cache settings
    CACHE_TTL = 300  # 5 minutes
    CACHE_MAX_SIZE = 100
    
    # ==========================================================================
    # MONITORING AND ALERTING
    # ==========================================================================
    
    # Health check settings
    HEALTH_CHECK_ENABLED = True
    HEALTH_CHECK_INTERVAL = 30
    HEALTH_CHECK_TIMEOUT = 10
    
    # Alert thresholds
    MEMORY_ALERT_THRESHOLD_MB = 400
    CPU_ALERT_THRESHOLD_PERCENT = 80
    ERROR_RATE_THRESHOLD = 10
    RESPONSE_TIME_THRESHOLD_MS = 5000
    
    # Metrics collection
    METRICS_ENABLED = True
    METRICS_COLLECTION_INTERVAL = 60  # seconds
    
    # ==========================================================================
    # ERROR HANDLING
    # ==========================================================================
    
    @staticmethod
    def get_error_config() -> Dict[str, Any]:
        """Get error handling configuration"""
        return {
            "max_retries": 3,
            "retry_delay": 5,  # seconds
            "backoff_factor": 2,
            "circuit_breaker": {
                "enabled": True,
                "failure_threshold": 5,
                "recovery_timeout": 60,
                "expected_exception": Exception
            },
            "error_notifications": {
                "enabled": True,
                "channels": ["telegram", "log"],
                "throttle_minutes": 15
            }
        }
    
    # ==========================================================================
    # BACKUP CONFIGURATION
    # ==========================================================================
    
    BACKUP_ENABLED = True
    BACKUP_SCHEDULE = "0 2 * * *"  # Daily at 2 AM
    BACKUP_RETENTION_DAYS = 30
    BACKUP_COMPRESSION = True
    
    @staticmethod
    def get_backup_config() -> Dict[str, Any]:
        """Get backup configuration"""
        return {
            "enabled": True,
            "types": ["full", "config", "logs"],
            "schedule": {
                "full": "0 2 * * 0",      # Weekly on Sunday
                "config": "0 2 * * *",    # Daily
                "logs": "0 */6 * * *"     # Every 6 hours
            },
            "retention": {
                "full": 8,     # 8 weeks
                "config": 30,  # 30 days
                "logs": 7      # 7 days
            },
            "compression": True,
            "verification": True
        }
    
    # ==========================================================================
    # BEGET VPS SPECIFIC SETTINGS
    # ==========================================================================
    
    # Resource limits for Beget VPS
    VPS_RESOURCE_LIMITS = {
        "memory_limit_mb": 512,      # Adjust based on VPS plan
        "cpu_limit_percent": 50,     # Half of CPU for 1-core VPS
        "disk_limit_gb": 10,         # Disk space limit
        "network_limit_mbps": 10     # Network bandwidth limit
    }
    
    # Beget-specific optimizations
    BEGET_OPTIMIZATIONS = {
        "worker_processes": 1,       # Single worker for small VPS
        "worker_connections": 100,
        "keepalive_timeout": 30,
        "client_max_body_size": "50m",
        "client_body_timeout": 30,
        "client_header_timeout": 30
    }
    
    # ==========================================================================
    # GOOGLE SHEETS CONFIGURATION
    # ==========================================================================
    
    GOOGLE_SHEETS_CONFIG = {
        "api_version": "v4",
        "scopes": ["https://www.googleapis.com/auth/spreadsheets"],
        "batch_update_enabled": True,
        "batch_size": 100,
        "rate_limit": {
            "requests_per_minute": 100,
            "requests_per_day": 50000
        },
        "retry_config": {
            "max_retries": 3,
            "backoff_factor": 2,
            "status_codes": [429, 500, 502, 503, 504]
        }
    }
    
    # ==========================================================================
    # TELEGRAM BOT CONFIGURATION
    # ==========================================================================
    
    TELEGRAM_CONFIG = {
        "parse_mode": "HTML",
        "timeout": 30,
        "read_timeout": 30,
        "write_timeout": 30,
        "connect_timeout": 30,
        "pool_timeout": 30,
        "rate_limit": {
            "enabled": True,
            "max_burst": 30,
            "max_rate": 20  # messages per second
        },
        "webhook": {
            "enabled": False,  # Use polling for VPS
            "host": "0.0.0.0",
            "port": 8080,
            "url_path": "/webhook"
        }
    }
    
    # ==========================================================================
    # ENVIRONMENT VALIDATION
    # ==========================================================================
    
    @staticmethod
    def validate_production_environment():
        """Validate production environment setup"""
        required_env_vars = [
            "BOT_TOKEN",
            "GOOGLE_SPREADSHEET_ID",
            "ADMIN_CHAT_ID"
        ]
        
        missing_vars = []
        for var in required_env_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {missing_vars}")
        
        # Check file permissions
        sensitive_files = [
            "/home/serebro-bot/serebro-telegram-bot/.env",
            "/home/serebro-bot/serebro-telegram-bot/service_account.json"
        ]
        
        for file_path in sensitive_files:
            if os.path.exists(file_path):
                file_stat = os.stat(file_path)
                if file_stat.st_mode & 0o077:  # Check if group/others have permissions
                    raise PermissionError(f"File {file_path} has insecure permissions")
        
        return True
    
    # ==========================================================================
    # STARTUP CONFIGURATION
    # ==========================================================================
    
    @staticmethod
    def apply_production_settings():
        """Apply production-specific settings"""
        
        # Set environment variables for Python optimization
        for key, value in ProductionConfig.MEMORY_OPTIMIZATION.items():
            os.environ[key] = value
        
        # Configure logging
        logging.config.dictConfig(ProductionConfig.get_logging_config())
        
        # Validate environment
        ProductionConfig.validate_production_environment()
        
        logger = logging.getLogger("serebro_bot.production")
        logger.info("Production configuration applied successfully")
        logger.info(f"Resource limits: {ProductionConfig.VPS_RESOURCE_LIMITS}")
        logger.info(f"Memory optimization enabled: {ProductionConfig.MEMORY_OPTIMIZATION}")
        
        return True

# =============================================================================
# PRODUCTION UTILITIES
# =============================================================================

class ProductionMetrics:
    """Production metrics collection"""
    
    def __init__(self):
        self.logger = logging.getLogger("performance")
        self.start_time = None
        self.request_count = 0
        self.error_count = 0
    
    def record_request(self, request_type: str, duration_ms: float):
        """Record request metrics"""
        self.request_count += 1
        self.logger.info({
            "type": "request",
            "request_type": request_type,
            "duration_ms": duration_ms,
            "count": self.request_count
        })
    
    def record_error(self, error_type: str, error_message: str):
        """Record error metrics"""
        self.error_count += 1
        self.logger.error({
            "type": "error",
            "error_type": error_type,
            "error_message": error_message,
            "count": self.error_count
        })

class ProductionHealthCheck:
    """Production health check utilities"""
    
    @staticmethod
    def check_system_health() -> Dict[str, Any]:
        """Perform comprehensive system health check"""
        import psutil
        import time
        
        health_status = {
            "timestamp": time.time(),
            "status": "healthy",
            "checks": {}
        }
        
        try:
            # Memory check
            memory = psutil.virtual_memory()
            health_status["checks"]["memory"] = {
                "used_percent": memory.percent,
                "available_mb": memory.available / 1024 / 1024,
                "status": "ok" if memory.percent < 80 else "warning"
            }
            
            # CPU check
            cpu_percent = psutil.cpu_percent(interval=1)
            health_status["checks"]["cpu"] = {
                "usage_percent": cpu_percent,
                "status": "ok" if cpu_percent < 80 else "warning"
            }
            
            # Disk check
            disk = psutil.disk_usage("/")
            health_status["checks"]["disk"] = {
                "used_percent": (disk.used / disk.total) * 100,
                "free_gb": disk.free / 1024 / 1024 / 1024,
                "status": "ok" if (disk.used / disk.total) < 0.9 else "warning"
            }
            
            # Determine overall status
            warning_checks = [check for check in health_status["checks"].values() 
                            if check.get("status") == "warning"]
            if warning_checks:
                health_status["status"] = "warning"
                
        except Exception as e:
            health_status["status"] = "error"
            health_status["error"] = str(e)
        
        return health_status

# Export configuration
__all__ = [
    "ProductionConfig",
    "ProductionMetrics", 
    "ProductionHealthCheck"
]