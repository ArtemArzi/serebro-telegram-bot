"""
Keyboard layouts for Serebro Telegram Bot
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from config.settings import settings

class Keyboards:
    """Factory class for creating bot keyboards"""
    
    @staticmethod
    def main_menu() -> InlineKeyboardMarkup:
        """Enhanced main menu keyboard with improved UX and visual hierarchy"""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            # Top row - Primary actions (most important)
            [
                InlineKeyboardButton(text="📸 Загрузить работы", callback_data="upload_media"),
                InlineKeyboardButton(text="📊 Моя статистика", callback_data="show_stats")
            ],
            # Middle row - Secondary features
            [
                InlineKeyboardButton(text="💡 Инструкция", callback_data="show_instruction_detailed")
            ],
            # Bottom row - Support (least prominent but accessible)
            [
                InlineKeyboardButton(text="❓ Помощь и поддержка", callback_data="show_help")
            ]
        ])
        return keyboard
    
    @staticmethod
    def salon_selection() -> InlineKeyboardMarkup:
        """Keyboard for salon selection"""
        # Create buttons for each salon
        salon_buttons = []
        for i, salon in enumerate(settings.SALONS):
            salon_buttons.append([
                InlineKeyboardButton(
                    text=f"📍 {salon}",
                    callback_data=f"salon_{i}"
                )
            ])
        
        # Add back button
        salon_buttons.append([
            InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_upload")
        ])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=salon_buttons)
        return keyboard

    @staticmethod
    def master_category_selection() -> InlineKeyboardMarkup:
        """Keyboard for master category selection"""
        category_buttons = []
        for i, category in enumerate(settings.MASTER_CATEGORIES):
            category_buttons.append([
                InlineKeyboardButton(
                    text=f"🏷️ {category}",
                    callback_data=f"master_category_{i}"
                )
            ])

        category_buttons.append([
            InlineKeyboardButton(text="◀️ Назад к салонам", callback_data="back_to_salon")
        ])

        keyboard = InlineKeyboardMarkup(inline_keyboard=category_buttons)
        return keyboard
    
    @staticmethod
    def upload_confirmation(
        salon: str,
        name: str,
        photo_count: int,
        video_count: int,
        master_category: str = ""
    ) -> InlineKeyboardMarkup:
        """Confirmation keyboard for upload"""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_upload")],
            [InlineKeyboardButton(text="✏️ Изменить имя", callback_data="edit_name")],
            [InlineKeyboardButton(text="🏷️ Изменить категорию", callback_data="edit_master_category")],
            [InlineKeyboardButton(text="📍 Изменить салон", callback_data="edit_salon")],
            [InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_upload")]
        ])
        return keyboard
    
    @staticmethod
    def upload_actions() -> InlineKeyboardMarkup:
        """Actions after starting upload process"""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📋 Инструкция", callback_data="show_instruction")],
            [InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_upload")]
        ])
        return keyboard
    
    @staticmethod
    def back_to_main() -> InlineKeyboardMarkup:
        """Simple back to main menu button"""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
        ])
        return keyboard
    
    @staticmethod
    def stats_actions() -> InlineKeyboardMarkup:
        """Actions in stats view"""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_stats")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
        ])
        return keyboard
    
    @staticmethod
    def admin_panel() -> InlineKeyboardMarkup:
        """Admin panel keyboard (for admin users)"""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📊 Статистика всех", callback_data="admin_all_stats")],
            [InlineKeyboardButton(text="📢 Рассылка", callback_data="admin_broadcast")],
            [InlineKeyboardButton(text="📈 Отчет за месяц", callback_data="admin_monthly_report")],
            [InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu")]
        ])
        return keyboard
    
    
    @staticmethod
    def detailed_instruction_menu() -> InlineKeyboardMarkup:
        """Detailed instruction menu with different help topics"""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="📸 Как загружать", callback_data="help_upload"),
                InlineKeyboardButton(text="📊 Статистика", callback_data="help_stats")
            ],
            [
                InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
            ]
        ])
        return keyboard
    
    @staticmethod
    def cancel_keyboard() -> ReplyKeyboardMarkup:
        """Cancel action keyboard"""
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="❌ Отменить")]
            ],
            resize_keyboard=True,
            one_time_keyboard=True
        )
        return keyboard
    
    @staticmethod
    def remove_keyboard() -> dict:
        """Remove keyboard markup"""
        return {"reply_markup": {"remove_keyboard": True}}
    
    @staticmethod
    def media_upload_progress() -> InlineKeyboardMarkup:
        """Keyboard for media upload progress"""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📋 Показать загруженное", callback_data="show_uploaded")],
            [InlineKeyboardButton(text="➡️ Продолжить", callback_data="continue_upload")],
            [InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_upload")]
        ])
        return keyboard

class CallbackData:
    """Callback data constants"""
    
    # Main actions
    UPLOAD_MEDIA = "upload_media"
    SHOW_STATS = "show_stats"
    SHOW_HELP = "show_help"
    MAIN_MENU = "main_menu"
    
    # Enhanced menu actions
    SHOW_INSTRUCTION_DETAILED = "show_instruction_detailed"
    
    # Detailed help system
    HELP_UPLOAD = "help_upload"
    HELP_STATS = "help_stats"
    
    # Upload process
    SALON_PREFIX = "salon_"
    MASTER_CATEGORY_PREFIX = "master_category_"
    CONFIRM_UPLOAD = "confirm_upload"
    CANCEL_UPLOAD = "cancel_upload"
    BACK_TO_UPLOAD = "back_to_upload"
    BACK_TO_SALON = "back_to_salon"
    SHOW_INSTRUCTION = "show_instruction"
    CONTINUE_UPLOAD = "continue_upload"
    SHOW_UPLOADED = "show_uploaded"
    
    # Edit actions
    EDIT_NAME = "edit_name"
    EDIT_MASTER_CATEGORY = "edit_master_category"
    EDIT_SALON = "edit_salon"
    
    # Stats actions
    REFRESH_STATS = "refresh_stats"
    
    # Admin actions
    ADMIN_ALL_STATS = "admin_all_stats"
    ADMIN_BROADCAST = "admin_broadcast"
    ADMIN_MONTHLY_REPORT = "admin_monthly_report"
    
    @staticmethod
    def parse_salon_callback(callback_data: str) -> int:
        """Parse salon index from callback data"""
        if callback_data.startswith(CallbackData.SALON_PREFIX):
            return int(callback_data[len(CallbackData.SALON_PREFIX):])
        raise ValueError(f"Invalid salon callback data: {callback_data}")
    
    @staticmethod
    def is_salon_callback(callback_data: str) -> bool:
        """Check if callback data is salon selection"""
        return callback_data.startswith(CallbackData.SALON_PREFIX)

    @staticmethod
    def parse_master_category_callback(callback_data: str) -> int:
        """Parse master category index from callback data"""
        if callback_data.startswith(CallbackData.MASTER_CATEGORY_PREFIX):
            return int(callback_data[len(CallbackData.MASTER_CATEGORY_PREFIX):])
        raise ValueError(f"Invalid master category callback data: {callback_data}")

    @staticmethod
    def is_master_category_callback(callback_data: str) -> bool:
        """Check if callback data is master category selection"""
        return callback_data.startswith(CallbackData.MASTER_CATEGORY_PREFIX)

# Keyboard utils
class KeyboardUtils:
    """Utility functions for keyboards"""
    
    @staticmethod
    def create_number_keyboard(numbers: list, callback_prefix: str) -> InlineKeyboardMarkup:
        """Create keyboard with number buttons"""
        buttons = []
        row = []
        
        for i, number in enumerate(numbers):
            row.append(InlineKeyboardButton(
                text=str(number),
                callback_data=f"{callback_prefix}{number}"
            ))
            
            # 3 buttons per row
            if (i + 1) % 3 == 0 or i == len(numbers) - 1:
                buttons.append(row)
                row = []
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        return keyboard
    
    @staticmethod
    def create_yes_no_keyboard(yes_callback: str, no_callback: str) -> InlineKeyboardMarkup:
        """Create Yes/No keyboard"""
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Да", callback_data=yes_callback),
                InlineKeyboardButton(text="❌ Нет", callback_data=no_callback)
            ]
        ])
        return keyboard

# Export keyboards and utils
__all__ = [
    "Keyboards",
    "CallbackData", 
    "KeyboardUtils"
]
