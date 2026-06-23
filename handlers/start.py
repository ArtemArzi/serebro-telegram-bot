"""
Start handlers for Serebro Telegram Bot
Handles /start, /help, /stats commands and main navigation
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from datetime import datetime

from config.settings import settings, Messages
from utils.keyboards import Keyboards, CallbackData
from utils.states import UploadStates
from utils.logging_config import BotLoggers
from utils.user_stats import UserStatsUtils, MotivationalMessages

# Initialize router and logger
router = Router()
logger = BotLoggers.get_handler_logger("start")

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    """Handle /start command with personalized welcome"""
    try:
        user_id = message.from_user.id
        username = message.from_user.username or "Unknown"
        first_name = message.from_user.first_name or "Мастер"
        
        logger.info(f"User {user_id} ({username}) started the bot")
        
        # Clear any existing state
        await state.clear()
        
        # Try to get user stats for personalization
        try:
            from services.google_sheets import GoogleSheetsService
            sheets_service = GoogleSheetsService()
            user_stats = await sheets_service.get_user_stats(user_id)
            
            # If user has previous activity, show personalized message
            if user_stats['upload_count'] > 0:
                welcome_text = UserStatsUtils.format_personalized_welcome(
                    first_name=first_name,
                    monthly_stats=user_stats,
                    user_rank=None,  # TODO: Implement ranking
                    total_users=None  # TODO: Get total users count
                )
            else:
                welcome_text = Messages.START_MESSAGE
                
        except Exception as stats_error:
            logger.warning(f"Could not get user stats for personalization: {stats_error}")
            welcome_text = Messages.START_MESSAGE
        
        # Send welcome message with enhanced main menu
        await message.answer(
            welcome_text,
            reply_markup=Keyboards.main_menu()
        )
        
    except Exception as e:
        logger.error(f"Error in start command: {e}")
        await message.answer(Messages.ERROR_MESSAGE)

@router.message(Command("help"))
async def cmd_help(message: Message):
    """Handle /help command"""
    try:
        user_id = message.from_user.id
        logger.info(f"User {user_id} requested help")
        
        await message.answer(
            Messages.HELP_MESSAGE,
            reply_markup=Keyboards.back_to_main()
        )
        
    except Exception as e:
        logger.error(f"Error in help command: {e}")
        await message.answer(Messages.ERROR_MESSAGE)

@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Handle /stats command"""
    try:
        user_id = message.from_user.id
        logger.info(f"User {user_id} requested stats")
        
        # Import Google Sheets service
        from services.google_sheets import GoogleSheetsService
        
        try:
            # Try to get actual stats from Google Sheets
            sheets_service = GoogleSheetsService()
            user_stats = await sheets_service.get_user_stats(user_id)
            
            # Get Russian month name
            from utils.user_stats import UserStatsUtils
            current_month = UserStatsUtils.get_russian_month_name(datetime.now().month)
            
            stats_text = Messages.STATS_MESSAGE.format(
                month=current_month,
                year=user_stats['year'],
                total_photos=user_stats['total_photos'],
                total_videos=user_stats['total_videos'],
                upload_count=user_stats['upload_count'],
                telegram_id=user_id
            )
            
        except Exception as sheets_error:
            logger.warning(f"Failed to get stats from Google Sheets: {sheets_error}")
            
            # Fallback to placeholder message
            # Get Russian month name
            from utils.user_stats import UserStatsUtils
            current_month = UserStatsUtils.get_russian_month_name(datetime.now().month)
            current_year = datetime.now().year
            
            stats_text = Messages.STATS_MESSAGE.format(
                month=current_month,
                year=current_year,
                total_photos=0,
                total_videos=0,
                upload_count=0,
                telegram_id=user_id
            )
            stats_text += "\n\n⚠️ Данные могут быть неточными из-за проблем с базой данных."
        
        await message.answer(
            stats_text,
            reply_markup=Keyboards.stats_actions()
        )
        
    except Exception as e:
        logger.error(f"Error in stats command: {e}")
        await message.answer(Messages.ERROR_MESSAGE)


@router.message(Command("test_sheets"))
async def cmd_test_sheets(message: Message):
    """Test Google Sheets connection - admin only"""
    try:
        user_id = message.from_user.id
        
        # Check if user is admin (simple check by user ID)
        if user_id != settings.ADMIN_USER_ID:
            logger.warning(f"Non-admin user {user_id} tried to test sheets")
            await message.answer("❌ Эта команда доступна только администратору.")
            return
        
        logger.info(f"Admin {user_id} testing Google Sheets connection")
        
        # Test Google Sheets connection
        from services.google_sheets import GoogleSheetsService
        
        await message.answer("🔄 Тестирую подключение к Google Sheets...")
        
        try:
            sheets_service = GoogleSheetsService()
            
            # Test initialization
            await sheets_service.initialize()
            
            # Test adding a dummy record
            test_result = await sheets_service.add_upload_record(
                name="TEST USER",
                salon="TEST SALON",
                master_category="VIP МАСТЕР",
                photo_count=1,
                video_count=1,
                telegram_id=999999999  # Dummy ID
            )
            
            if test_result['success']:
                await message.answer("✅ Google Sheets работает корректно!\n\n📊 Детали:\n" + 
                                   f"• Соединение: успешно\n" +
                                   f"• Запись данных: успешно\n" +
                                   f"• Лист: {sheets_service.sheet_name}\n" +
                                   f"• Таблица ID: {sheets_service.spreadsheet_id[:20]}...")
            else:
                await message.answer(f"❌ Ошибка при записи в Google Sheets:\n{test_result.get('error', 'Unknown error')}")
                
        except Exception as sheets_error:
            logger.error(f"Google Sheets test failed: {sheets_error}")
            await message.answer(f"❌ Ошибка подключения к Google Sheets:\n{str(sheets_error)}")
        
    except Exception as e:
        logger.error(f"Error in test sheets command: {e}")
        await message.answer("❌ Произошла ошибка при тестировании.")

# Callback query handlers
@router.callback_query(F.data == CallbackData.UPLOAD_MEDIA)
async def callback_upload_media(callback: CallbackQuery, state: FSMContext):
    """Handle upload media button"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} started media upload process")
        
        # Set FSM state to waiting for media
        await state.set_state(UploadStates.waiting_for_media)
        
        # Initialize state data
        await state.update_data(
            user_id=user_id,
            upload_date=datetime.now().isoformat(),
            photos=[],
            videos=[],
            photo_count=0,
            video_count=0
        )
        
        # Edit message with upload instructions
        await callback.message.edit_text(
            Messages.UPLOAD_INSTRUCTION,
            reply_markup=Keyboards.upload_actions()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in upload media callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.SHOW_STATS)
async def callback_show_stats(callback: CallbackQuery):
    """Handle show stats button"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} requested stats via callback")
        
        # Import Google Sheets service
        from services.google_sheets import GoogleSheetsService
        
        try:
            # Try to get actual stats from Google Sheets
            sheets_service = GoogleSheetsService()
            user_stats = await sheets_service.get_user_stats(user_id)
            
            # Get Russian month name
            from utils.user_stats import UserStatsUtils
            current_month = UserStatsUtils.get_russian_month_name(datetime.now().month)
            
            stats_text = Messages.STATS_MESSAGE.format(
                month=current_month,
                year=user_stats['year'],
                total_photos=user_stats['total_photos'],
                total_videos=user_stats['total_videos'],
                upload_count=user_stats['upload_count'],
                telegram_id=user_id
            )
            
        except Exception as sheets_error:
            logger.warning(f"Failed to get stats from Google Sheets in callback: {sheets_error}")
            
            # Fallback to placeholder message
            # Get Russian month name
            from utils.user_stats import UserStatsUtils
            current_month = UserStatsUtils.get_russian_month_name(datetime.now().month)
            current_year = datetime.now().year
            
            stats_text = Messages.STATS_MESSAGE.format(
                month=current_month,
                year=current_year,
                total_photos=0,
                total_videos=0,
                upload_count=0,
                telegram_id=user_id
            )
            stats_text += "\n\n⚠️ Данные могут быть неточными из-за проблем с базой данных."
        
        await callback.message.edit_text(
            stats_text,
            reply_markup=Keyboards.stats_actions()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in show stats callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.SHOW_HELP)
async def callback_show_help(callback: CallbackQuery):
    """Handle show help button"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} requested help via callback")
        
        await callback.message.edit_text(
            Messages.HELP_MESSAGE,
            reply_markup=Keyboards.back_to_main()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in show help callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.MAIN_MENU)
async def callback_main_menu(callback: CallbackQuery, state: FSMContext):
    """Handle back to main menu button"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} returned to main menu")
        
        # Clear any existing state
        await state.clear()
        
        await callback.message.edit_text(
            Messages.START_MESSAGE,
            reply_markup=Keyboards.main_menu()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in main menu callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.SHOW_INSTRUCTION)
async def callback_show_instruction(callback: CallbackQuery):
    """Handle show instruction button"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} requested upload instruction")
        
        await callback.answer(
            Messages.UPLOAD_INSTRUCTION_SHORT,
            show_alert=True
        )
        
    except Exception as e:
        logger.error(f"Error in show instruction callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.REFRESH_STATS)
async def callback_refresh_stats(callback: CallbackQuery):
    """Handle refresh stats button"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} refreshed stats")
        
        # Import Google Sheets service
        from services.google_sheets import GoogleSheetsService
        
        try:
            # Try to get actual stats from Google Sheets
            sheets_service = GoogleSheetsService()
            user_stats = await sheets_service.get_user_stats(user_id)
            
            # Get Russian month name
            from utils.user_stats import UserStatsUtils
            current_month = UserStatsUtils.get_russian_month_name(datetime.now().month)
            
            stats_text = Messages.STATS_MESSAGE.format(
                month=current_month,
                year=user_stats['year'],
                total_photos=user_stats['total_photos'],
                total_videos=user_stats['total_videos'],
                upload_count=user_stats['upload_count'],
                telegram_id=user_id
            )
            
        except Exception as sheets_error:
            logger.warning(f"Failed to refresh stats from Google Sheets: {sheets_error}")
            
            # Fallback to placeholder message
            # Get Russian month name
            from utils.user_stats import UserStatsUtils
            current_month = UserStatsUtils.get_russian_month_name(datetime.now().month)
            current_year = datetime.now().year
            
            stats_text = Messages.STATS_MESSAGE.format(
                month=current_month,
                year=current_year,
                total_photos=0,
                total_videos=0,
                upload_count=0,
                telegram_id=user_id
            )
            stats_text += "\n\n⚠️ Данные могут быть неточными из-за проблем с базой данных."
        
        # Check if the message content would actually change
        current_text = callback.message.text
        if current_text != stats_text:
            await callback.message.edit_text(
                stats_text,
                reply_markup=Keyboards.stats_actions()
            )
            await callback.answer("Статистика обновлена")
        else:
            await callback.answer("Статистика уже актуальна")
        
    except Exception as e:
        logger.error(f"Error in refresh stats callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.CANCEL_UPLOAD)
async def callback_cancel_upload(callback: CallbackQuery, state: FSMContext):
    """Handle cancel upload button"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} cancelled upload")
        
        # Clear state
        await state.clear()
        
        await callback.message.edit_text(
            "❌ Загрузка отменена. Вы вернулись в главное меню.",
            reply_markup=Keyboards.main_menu()
        )
        
        await callback.answer("Загрузка отменена")
        
    except Exception as e:
        logger.error(f"Error in cancel upload callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.message(Command("monthly_report"))
async def cmd_monthly_report(message: Message):
    """Generate and send monthly report (admin only)"""
    try:
        user_id = message.from_user.id
        
        # Check if user is admin
        if user_id != settings.ADMIN_USER_ID:
            logger.warning(f"Non-admin user {user_id} tried to generate monthly report")
            await message.answer("❌ Эта команда доступна только администратору.")
            return
        
        logger.info(f"Admin {user_id} requested monthly report")
        
        # Send loading message
        loading_msg = await message.answer("🔄 Генерирую месячный отчет...")
        
        try:
            # Import and create report generator
            from services.report_generator import create_report_generator
            
            # Create report generator with bot instance
            bot = message.bot
            report_generator = await create_report_generator(bot)
            
            # Parse command arguments for specific month/year (optional)
            # Format: /monthly_report or /monthly_report 12 2024
            args = message.text.split()[1:] if message.text else []
            month = None
            year = None
            
            if len(args) >= 2:
                try:
                    month = int(args[0])
                    year = int(args[1])
                    if month < 1 or month > 12:
                        raise ValueError("Invalid month")
                except ValueError:
                    await loading_msg.edit_text("❌ Неверный формат. Используйте: /monthly_report [месяц] [год]")
                    return
            
            # Generate and send report to current chat
            success = await report_generator.send_monthly_report(
                chat_id=message.chat.id,
                month=month,
                year=year
            )
            
            if success:
                await loading_msg.edit_text("✅ Месячный отчет отправлен!")
            else:
                await loading_msg.edit_text("❌ Ошибка при генерации отчета. Проверьте логи.")
                
        except Exception as report_error:
            logger.error(f"Failed to generate monthly report: {report_error}")
            await loading_msg.edit_text(f"❌ Ошибка при генерации отчета:\n{str(report_error)}")
        
    except Exception as e:
        logger.error(f"Error in monthly report command: {e}")
        await message.answer("❌ Произошла ошибка при обработке команды.")

@router.message(Command("detailed_report"))
async def cmd_detailed_report(message: Message):
    """Generate and send detailed monthly report (admin only)"""
    try:
        user_id = message.from_user.id
        
        # Check if user is admin
        if user_id != settings.ADMIN_USER_ID:
            logger.warning(f"Non-admin user {user_id} tried to generate detailed report")
            await message.answer("❌ Эта команда доступна только администратору.")
            return
        
        logger.info(f"Admin {user_id} requested detailed monthly report")
        
        # Send loading message
        loading_msg = await message.answer("🔄 Генерирую подробный отчет...")
        
        try:
            # Import and create report generator
            from services.report_generator import create_report_generator
            
            # Create report generator
            report_generator = await create_report_generator()
            
            # Parse command arguments for specific month/year
            args = message.text.split()[1:] if message.text else []
            
            if len(args) >= 2:
                try:
                    month = int(args[0])
                    year = int(args[1])
                    if month < 1 or month > 12:
                        raise ValueError("Invalid month")
                except ValueError:
                    await loading_msg.edit_text("❌ Неверный формат. Используйте: /detailed_report [месяц] [год]")
                    return
            else:
                # Use previous month by default
                now = datetime.now()
                if now.month == 1:
                    month = 12
                    year = now.year - 1
                else:
                    month = now.month - 1
                    year = now.year
            
            # Generate detailed report
            detailed_text = await report_generator.get_detailed_report(month, year)
            
            # Split message if too long (Telegram limit is ~4096 characters)
            if len(detailed_text) > 4000:
                # Send in parts
                parts = []
                current_part = ""
                
                for line in detailed_text.split('\n'):
                    if len(current_part + line + '\n') > 4000:
                        parts.append(current_part)
                        current_part = line + '\n'
                    else:
                        current_part += line + '\n'
                
                if current_part:
                    parts.append(current_part)
                
                await loading_msg.edit_text(parts[0])
                
                for part in parts[1:]:
                    await message.answer(part)
            else:
                await loading_msg.edit_text(detailed_text)
                
        except Exception as report_error:
            logger.error(f"Failed to generate detailed report: {report_error}")
            await loading_msg.edit_text(f"❌ Ошибка при генерации подробного отчета:\n{str(report_error)}")
        
    except Exception as e:
        logger.error(f"Error in detailed report command: {e}")
        await message.answer("❌ Произошла ошибка при обработке команды.")

@router.message(Command("test_auto_report"))
async def cmd_test_auto_report(message: Message):
    """Test automatic monthly report generation (admin only)"""
    try:
        user_id = message.from_user.id
        
        # Check if user is admin
        if user_id != settings.ADMIN_USER_ID:
            logger.warning(f"Non-admin user {user_id} tried to test auto report")
            await message.answer("❌ Эта команда доступна только администратору.")
            return
        
        logger.info(f"Admin {user_id} testing automatic report generation")
        
        # Send loading message
        loading_msg = await message.answer("🔄 Тестирую автоматическую генерацию отчета...")
        
        try:
            # Import and create report generator
            from services.report_generator import create_report_generator
            
            # Create report generator with bot instance
            bot = message.bot
            report_generator = await create_report_generator(bot)
            
            # Send automatic report to admin chat (not current chat)
            success = await report_generator.send_auto_monthly_report()
            
            if success:
                await loading_msg.edit_text("✅ Тестовый автоматический отчет отправлен в админ-чат!")
            else:
                await loading_msg.edit_text("❌ Ошибка при отправке автоматического отчета. Проверьте логи.")
                
        except Exception as report_error:
            logger.error(f"Failed to test auto report: {report_error}")
            await loading_msg.edit_text(f"❌ Ошибка при тестировании автоматического отчета:\n{str(report_error)}")
        
    except Exception as e:
        logger.error(f"Error in test auto report command: {e}")
        await message.answer("❌ Произошла ошибка при обработке команды.")

# Error handlers for unknown commands or messages in wrong state
@router.message(StateFilter(None))
async def handle_unknown_message(message: Message):
    """Handle messages when not in any specific state"""
    try:
        user_id = message.from_user.id
        message_text = message.text or "media"
        
        logger.info(f"User {user_id} sent unknown message: {message_text}")
        
        await message.answer(
            "🤔 Я не понимаю эту команду. Используйте кнопки меню для навигации.",
            reply_markup=Keyboards.main_menu()
        )
        
    except Exception as e:
        logger.error(f"Error handling unknown message: {e}")
        await message.answer(Messages.ERROR_MESSAGE)

# Enhanced Menu Callback Handlers

@router.callback_query(F.data == CallbackData.SHOW_INSTRUCTION_DETAILED)
async def callback_show_detailed_instruction(callback: CallbackQuery):
    """Handle detailed instruction button"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} accessed detailed instruction menu")
        
        await callback.message.edit_text(
            "📋 Выберите раздел справки:",
            reply_markup=Keyboards.detailed_instruction_menu()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in detailed instruction callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)

@router.callback_query(F.data == CallbackData.HELP_UPLOAD)
async def callback_help_upload(callback: CallbackQuery):
    """Handle upload help"""
    try:
        user_id = callback.from_user.id
        logger.info(f"User {user_id} requested upload help")
        
        await callback.message.edit_text(
            Messages.DETAILED_UPLOAD_HELP,
            reply_markup=Keyboards.back_to_main()
        )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Error in upload help callback: {e}")
        await callback.answer("Произошла ошибка", show_alert=True)



# Export router
__all__ = ["router"]
