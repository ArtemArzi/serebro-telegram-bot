"""
Logging configuration for Serebro Telegram Bot
"""
import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path
from config.settings import settings

class BotLogger:
    """Custom logger configuration for the bot"""
    
    def __init__(self):
        self.logger = None
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging configuration with rotation"""
        
        # Create logs directory if it doesn't exist
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # Configure root logger
        self.logger = logging.getLogger("serebro_bot")
        self.logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
        
        # Remove existing handlers to avoid duplicates
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # File handler with rotation
        file_handler = logging.handlers.RotatingFileHandler(
            filename=settings.LOG_FILE,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        
        # Console handler for development
        console_handler = logging.StreamHandler()
        
        # Formatter
        formatter = logging.Formatter(
            fmt='%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Apply formatter to handlers
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        self.logger.addHandler(file_handler)
        
        # Add console handler only in development
        if settings.ENVIRONMENT == "development":
            self.logger.addHandler(console_handler)
        
        # Prevent propagation to root logger
        self.logger.propagate = False
        
        self.logger.info("Logging system initialized")
    
    def get_logger(self):
        """Get configured logger instance"""
        return self.logger

class LoggerMixin:
    """Mixin to add logging capability to classes"""
    
    @property
    def logger(self):
        """Get logger for the class"""
        return logging.getLogger(f"serebro_bot.{self.__class__.__name__}")

# Structured logging helpers
class LogContext:
    """Helper for structured logging with context"""
    
    @staticmethod
    def user_action(user_id: int, action: str, **kwargs):
        """Log user action with context"""
        context = {
            "user_id": user_id,
            "action": action,
            "timestamp": datetime.now().isoformat(),
            **kwargs
        }
        return context
    
    @staticmethod
    def error_context(error: Exception, user_id: int = None, **kwargs):
        """Log error with context"""
        context = {
            "error_type": type(error).__name__,
            "error_message": str(error),
            "user_id": user_id,
            "timestamp": datetime.now().isoformat(),
            **kwargs
        }
        return context
    
    @staticmethod
    def api_call(service: str, method: str, success: bool, **kwargs):
        """Log API call with context"""
        context = {
            "service": service,
            "method": method,
            "success": success,
            "timestamp": datetime.now().isoformat(),
            **kwargs
        }
        return context

# Pre-configured loggers for different components
class BotLoggers:
    """Pre-configured loggers for different bot components"""
    
    @staticmethod
    def get_handler_logger(handler_name: str):
        """Get logger for handlers"""
        return logging.getLogger(f"serebro_bot.handlers.{handler_name}")
    
    @staticmethod
    def get_service_logger(service_name: str):
        """Get logger for services"""
        return logging.getLogger(f"serebro_bot.services.{service_name}")
    
    @staticmethod
    def get_middleware_logger():
        """Get logger for middleware"""
        return logging.getLogger("serebro_bot.middleware")
    
    @staticmethod
    def get_main_logger():
        """Get main application logger"""
        return logging.getLogger("serebro_bot.main")

# Logging decorators
def log_function_call(logger_name: str = None):
    """Decorator to log function calls"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(logger_name or f"serebro_bot.{func.__module__}")
            
            # Log function entry
            logger.debug(f"Entering {func.__name__} with args={args}, kwargs={kwargs}")
            
            try:
                result = func(*args, **kwargs)
                logger.debug(f"Function {func.__name__} completed successfully")
                return result
            except Exception as e:
                logger.error(f"Function {func.__name__} failed with error: {e}")
                raise
        
        return wrapper
    return decorator

def log_async_function_call(logger_name: str = None):
    """Decorator to log async function calls"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            logger = logging.getLogger(logger_name or f"serebro_bot.{func.__module__}")
            
            # Log function entry
            logger.debug(f"Entering async {func.__name__} with args={args}, kwargs={kwargs}")
            
            try:
                result = await func(*args, **kwargs)
                logger.debug(f"Async function {func.__name__} completed successfully")
                return result
            except Exception as e:
                logger.error(f"Async function {func.__name__} failed with error: {e}")
                raise
        
        return wrapper
    return decorator

# Initialize logging
bot_logger = BotLogger()

# Standalone setup function for backwards compatibility
def setup_logging():
    """
    Standalone function to setup logging for the bot.
    This function initializes the global bot_logger instance.
    """
    global bot_logger
    if bot_logger is None:
        bot_logger = BotLogger()
    else:
        # Re-setup logging if already initialized
        bot_logger.setup_logging()

# Export logging components
__all__ = [
    "BotLogger",
    "LoggerMixin", 
    "LogContext",
    "BotLoggers",
    "log_function_call",
    "log_async_function_call",
    "bot_logger",
    "setup_logging"
]