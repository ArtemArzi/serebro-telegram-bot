"""
Configuration settings for Serebro Telegram Bot
"""
import os
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file in project root
import pathlib
project_root = pathlib.Path(__file__).parent.parent
env_path = project_root / ".env"
load_dotenv(env_path)

class Settings:
    """Bot configuration settings"""
    
    # Telegram Bot Settings
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    
    # Google Sheets Settings
    GOOGLE_CREDENTIALS_FILE: str = os.getenv("GOOGLE_CREDENTIALS_FILE", "service_account.json")
    GOOGLE_SPREADSHEET_ID: str = os.getenv("GOOGLE_SPREADSHEET_ID", "")
    GOOGLE_SHEET_NAME: str = os.getenv("GOOGLE_SHEET_NAME", "Serebro_Data")
    
    # Chat Configuration
    ADMIN_CHAT_ID: int = int(os.getenv("ADMIN_CHAT_ID", "576619503"))
    MEDIA_CHAT_ID: int = int(os.getenv("MEDIA_CHAT_ID", "576619503"))  # Для медиафайлов, по умолчанию = admin
    ADMIN_USER_ID: int = int(os.getenv("ADMIN_USER_ID", "454049469"))  # User ID администратора для команд
    
    # Salon Configuration
    SALONS: List[str] = [
        "Энтузиастов 14",
        "Чернышевского 104", 
        "Проспект октября 48",
        "Проспект октября 107а",
        "Энтузиастов 16"
    ]

    # Master Category Configuration
    MASTER_CATEGORIES: List[str] = [
        "МАСТЕР 1 КАТЕГОРИИ",
        "ТОП МАСТЕР",
        "VIP МАСТЕР"
    ]
    
    # File Upload Limits
    MAX_PHOTOS_PER_UPLOAD: int = int(os.getenv("MAX_PHOTOS_PER_UPLOAD", "10"))
    MAX_VIDEOS_PER_UPLOAD: int = int(os.getenv("MAX_VIDEOS_PER_UPLOAD", "5"))
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "50"))
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/serebro_bot.log")
    
    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # Google Sheets Column Mapping
    SHEETS_COLUMNS = {
        "name": "A",           # Имя Фамилия
        "salon": "B",          # Адрес салона
        "master_category": "C", # Категория мастера
        "date": "D",           # Дата
        "photo_count": "E",    # Количество фото
        "video_count": "F",    # Количество видео
        "score": "G",          # Баллы (0, 1, 2)
        "telegram_id": "H"     # Telegram ID для статистики
    }
    
    # Validation
    @classmethod
    def validate(cls) -> bool:
        """Validate required settings"""
        required_fields = [
            cls.BOT_TOKEN,
            cls.GOOGLE_SPREADSHEET_ID,
        ]
        
        missing_fields = [field for field in required_fields if not field]
        
        if missing_fields:
            raise ValueError(f"Missing required environment variables")
        
        return True

# Global settings instance
settings = Settings()

# Messages
class Messages:
    """Bot message templates"""
    
    START_MESSAGE = """
🌟 Привет! Добро пожаловать в бот салона Serebro!

📸 Краткая инструкция:
1. Нажмите "Загрузить работы"
2. Отправьте фото/видео своих работ
3. Выберите салон и укажите имя
4. Получайте оценки от коллег

Готовы показать свои работы?
    """
    
    PERSONALIZED_START_MESSAGE = """
🌟 Привет, {first_name}!

Рады снова видеть вас в боте салона Serebro ✨

📊 Ваша активность за {current_month}:
• Загружено работ: {monthly_uploads}

📸 Продолжайте делиться своими работами!
    """
    
    UPLOAD_INSTRUCTION = """
📸 Инструкция по загрузке:

1. Выберите фото или видео из галереи
2. Можете выбрать до 10 фото и 5 видео одновременно
3. Отправьте как альбом или по отдельности
4. После загрузки выберите ваш салон
5. Выберите категорию мастера
6. Укажите ваше имя как в программе yclients

⚠️ Максимальный размер файла: 50MB
    """
    
    # Shortened version for callback alerts (under 200 chars)
    UPLOAD_INSTRUCTION_SHORT = """📸 Выберите фото/видео (до 10 фото, 5 видео), затем салон, категорию мастера и имя как в yclients. Макс. размер: 50MB"""
    
    CHOOSE_SALON = "📍 Выберите ваш салон:"

    CHOOSE_MASTER_CATEGORY = "🏷️ Выберите категорию мастера:"
    
    ENTER_NAME = """
👤 Введите ваше имя и фамилию 
(точно как в программе yclients):
    """
    
    UPLOAD_SUCCESS = """
✅ Ваши материалы успешно отправлены!

📊 Загружено:
• Фото: {photo_count}
• Видео: {video_count}
• Салон: {salon}
• Категория: {master_category}
• Имя: {name}

Ваши работы переданы на оценку. Баллы будут проставлены в ближайшее время.
    """
    
    STATS_MESSAGE = """
📊 Ваша статистика за {month} {year}:

• Загружено фото: {total_photos}
• Загружено видео: {total_videos}
• Количество загрузок: {upload_count}

Ваш Telegram ID: {telegram_id}
    """
    
    HELP_MESSAGE = """
🤖 Помощь по боту салона Serebro

📋 Основные команды:
• /start - Начать работу с ботом
• /stats - Посмотреть вашу статистику за месяц
• /help - Эта справка

📋 Команды администратора:
• /monthly_report - Генерировать месячный отчет
• /detailed_report - Подробный месячный отчет
• /test_auto_report - Тестовый автоматический отчет
• /test_sheets - Проверить подключение к Google Sheets

📸 Как загрузить работы:
1. Нажмите "Загрузить фото/видео"
2. Следуйте инструкциям
3. Дождитесь подтверждения

📊 Система оценок:
• 0 баллов - работа не понравилась
• 1 балл - работа понравилась
• 2 балла - работа очень понравилась

📅 Автоматические отчеты:
Месячные отчеты автоматически генерируются и отправляются администратору 1 числа каждого месяца в 9:00.

💬 По вопросам обращайтесь к администратору.
    """
    
    ERROR_MESSAGE = "❌ Произошла ошибка. Попробуйте позже или обратитесь к администратору."
    
    NO_STATS_MESSAGE = "📊 У вас пока нет загрузок за этот месяц."
    
    ADMIN_NOTIFICATION = """
🆕 Новая загрузка от сотрудника!

👤 Имя: {name}
📍 Салон: {salon}
🏷️ Категория: {master_category}
📅 Дата: {date}
📸 Фото: {photo_count}
🎥 Видео: {video_count}
🆔 Telegram ID: {telegram_id}

#новая_загрузка #{salon_tag}
    """
    
    
    
    DETAILED_UPLOAD_HELP = """
📸 Подробная инструкция по загрузке

1️⃣ Подготовка:
• Выберите лучшие фото ваших работ
• Убедитесь в хорошем качестве изображений
• Максимум 10 фото и 5 видео за раз

2️⃣ Загрузка:
• Нажмите кнопку "Загрузить работы"
• Отправьте фото/видео альбомом или по одному
• Дождитесь подтверждения загрузки

3️⃣ Выбор салона:
• Укажите, в каком салоне выполнена работа
• Это важно для правильной статистики

4️⃣ Категория мастера:
• Выберите вашу текущую категорию
• Это нужно для корректной аналитики

5️⃣ Указание имени:
• Введите имя точно как в yclients
• Это нужно для связи с базой данных

💡 Совет: Загружайте работы регулярно для получения максимальных баллов!
    """
    

# Export settings and messages
__all__ = ["settings", "Messages"]
