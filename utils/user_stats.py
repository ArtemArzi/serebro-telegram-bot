"""
User statistics and achievement utilities for Serebro Telegram Bot
"""
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import calendar

class UserStatsUtils:
    """Utility class for user statistics"""
    
    
    
    
    @staticmethod
    def format_personalized_welcome(
        first_name: str,
        monthly_stats: Dict,
        user_rank: int = None,
        total_users: int = None
    ) -> str:
        """Format personalized welcome message with simple stats"""
        # Get Russian month name
        russian_months = {
            1: "январь", 2: "февраль", 3: "март", 4: "апрель",
            5: "май", 6: "июнь", 7: "июль", 8: "август",
            9: "сентябрь", 10: "октябрь", 11: "ноябрь", 12: "декабрь"
        }
        current_month = russian_months.get(datetime.now().month, "август")
        
        from config.settings import Messages
        return Messages.PERSONALIZED_START_MESSAGE.format(
            first_name=first_name,
            current_month=current_month,
            monthly_uploads=monthly_stats.get('upload_count', 0)
        )
    
    
    @staticmethod
    def get_russian_month_name(month_num: int) -> str:
        """Get Russian month name by number"""
        russian_months = {
            1: "январь", 2: "февраль", 3: "март", 4: "апрель",
            5: "май", 6: "июнь", 7: "июль", 8: "август",
            9: "сентябрь", 10: "октябрь", 11: "ноябрь", 12: "декабрь"
        }
        return russian_months.get(month_num, "август")

class MotivationalMessages:
    """Motivational messages based on user activity"""
    
    HIGH_PERFORMER = [
        "Вы на верном пути к успеху! 🌟",
        "Отличная работа! Продолжайте в том же духе! 💪",
        "Ваш талант заслуживает признания! ✨"
    ]
    
    AVERAGE_PERFORMER = [
        "Каждая загрузка приближает к цели! 🎯",
        "Качество важнее количества! 💎",
        "Покажите свои лучшие работы! 📸"
    ]
    
    NEW_USER = [
        "Добро пожаловать в команду! 🤝",
        "Время показать свой талант! 🎨",
        "Ваша первая работа может стать шедевром! ✨"
    ]
    
    @staticmethod
    def get_motivational_message(upload_count: int, score: int) -> str:
        """Get appropriate motivational message"""
        import random
        
        if upload_count == 0:
            return random.choice(MotivationalMessages.NEW_USER)
        elif score > 50:
            return random.choice(MotivationalMessages.HIGH_PERFORMER)
        else:
            return random.choice(MotivationalMessages.AVERAGE_PERFORMER)

# Export classes
__all__ = ["UserStatsUtils", "MotivationalMessages"]