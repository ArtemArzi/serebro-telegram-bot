"""
Monthly Report Generator for Serebro Telegram Bot
Generates and sends monthly reports to administrators
"""
import asyncio
import calendar
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from config.settings import settings
from utils.logging_config import BotLoggers
from services.google_sheets import GoogleSheetsService

logger = BotLoggers.get_service_logger("report_generator")

@dataclass
class MonthlyReportData:
    """Data structure for monthly report"""
    total_uploads: int
    total_photos: int
    total_videos: int
    avg_score: float
    top_employees: List[Dict[str, Any]]  # [{'name': str, 'uploads': int, 'score': int}]
    salon_stats: Dict[str, int]  # {salon_name: upload_count}
    category_stats: Dict[str, int]  # {master_category: upload_count}
    period_start: str
    period_end: str
    month: int
    year: int

class MonthlyReportGenerator:
    """Service for generating and sending monthly reports"""
    
    def __init__(self, sheets_service: GoogleSheetsService, bot=None):
        self.sheets_service = sheets_service
        self.bot = bot
        
    async def generate_monthly_report(self, year: int, month: int) -> MonthlyReportData:
        """Generate monthly report for given month/year"""
        try:
            logger.info(f"Generating monthly report for {month}/{year}")
            
            # Get data from Google Sheets
            raw_data = await self.sheets_service.get_monthly_report(month, year)
            
            # Process and aggregate data
            report_data = await self._process_report_data(raw_data, month, year)
            
            logger.info(f"Monthly report generated successfully for {month}/{year}")
            return report_data
            
        except Exception as e:
            logger.error(f"Error generating monthly report: {e}")
            # Return empty report in case of error
            return self._get_empty_report(month, year)
    
    async def _process_report_data(self, raw_data: Dict[str, Any], month: int, year: int) -> MonthlyReportData:
        """Process raw data into report structure"""
        try:
            users = raw_data.get('users', [])
            
            # Calculate total statistics
            total_uploads = raw_data.get('total_uploads', 0)
            total_photos = raw_data.get('total_photos', 0)
            total_videos = raw_data.get('total_videos', 0)
            total_score = raw_data.get('total_score', 0)
            
            # Calculate average score
            avg_score = round(total_score / total_uploads, 2) if total_uploads > 0 else 0.0
            
            # Get top employees (sorted by score, then by uploads)
            top_employees = sorted(
                [
                    {
                        'name': user['name'],
                        'uploads': user['uploads'],
                        'score': user['score'],
                        'photos': user['photos'],
                        'videos': user['videos'],
                        'salon': user['salon'],
                        'master_category': user.get('master_category', '')
                    }
                    for user in users if user['uploads'] > 0
                ],
                key=lambda x: (x['score'], x['uploads']),
                reverse=True
            )[:10]  # Top 10 employees
            
            # Calculate salon statistics
            salon_stats = {}
            for user in users:
                salon = user['salon']
                if salon not in salon_stats:
                    salon_stats[salon] = 0
                salon_stats[salon] += user['uploads']
            
            # Sort salons by upload count
            salon_stats = dict(sorted(salon_stats.items(), key=lambda x: x[1], reverse=True))

            # Calculate master category statistics
            category_stats = {}
            for user in users:
                category = user.get('master_category') or "Не указана"
                if category not in category_stats:
                    category_stats[category] = 0
                category_stats[category] += user['uploads']

            category_stats = dict(sorted(category_stats.items(), key=lambda x: x[1], reverse=True))
            
            # Generate period strings
            month_name = calendar.month_name[month]
            period_start = f"01.{month:02d}.{year}"
            last_day = calendar.monthrange(year, month)[1]
            period_end = f"{last_day:02d}.{month:02d}.{year}"
            
            return MonthlyReportData(
                total_uploads=total_uploads,
                total_photos=total_photos,
                total_videos=total_videos,
                avg_score=avg_score,
                top_employees=top_employees,
                salon_stats=salon_stats,
                category_stats=category_stats,
                period_start=period_start,
                period_end=period_end,
                month=month,
                year=year
            )
            
        except Exception as e:
            logger.error(f"Error processing report data: {e}")
            return self._get_empty_report(month, year)
    
    def _get_empty_report(self, month: int, year: int) -> MonthlyReportData:
        """Return empty report structure"""
        month_name = calendar.month_name[month]
        last_day = calendar.monthrange(year, month)[1]
        
        return MonthlyReportData(
            total_uploads=0,
            total_photos=0,
            total_videos=0,
            avg_score=0.0,
            top_employees=[],
            salon_stats={},
            category_stats={},
            period_start=f"01.{month:02d}.{year}",
            period_end=f"{last_day:02d}.{month:02d}.{year}",
            month=month,
            year=year
        )
    
    def format_monthly_report(self, report_data: MonthlyReportData) -> str:
        """Format report data into beautiful text message"""
        try:
            month_name = calendar.month_name[report_data.month]
            
            # Header
            report_text = f"📊 МЕСЯЧНЫЙ ОТЧЕТ - {month_name} {report_data.year}\n\n"
            
            # General statistics
            report_text += "📈 ОБЩАЯ СТАТИСТИКА:\n"
            report_text += f"• Всего загрузок: {report_data.total_uploads}\n"
            report_text += f"• Всего фото: {report_data.total_photos}\n"
            report_text += f"• Всего видео: {report_data.total_videos}\n"
            report_text += f"• Средний балл: {report_data.avg_score}\n\n"
            
            # Top employees
            if report_data.top_employees:
                report_text += "🏆 ТОП СОТРУДНИКОВ:\n"
                for i, employee in enumerate(report_data.top_employees[:5], 1):
                    score_emoji = self._get_score_emoji(employee['score'])
                    category_text = f" / {employee['master_category']}" if employee.get('master_category') else ""
                    report_text += (f"{i}. {employee['name']}{category_text} - {employee['uploads']} загрузок "
                                    f"({employee['score']} баллов) {score_emoji}\n")
                report_text += "\n"
            else:
                report_text += "🏆 ТОП СОТРУДНИКОВ: нет данных\n\n"

            # Master category statistics
            if report_data.category_stats:
                report_text += "🏷️ СТАТИСТИКА ПО КАТЕГОРИЯМ:\n"
                for category, count in list(report_data.category_stats.items())[:5]:
                    report_text += f"• {category}: {count} загрузок\n"
                report_text += "\n"
            else:
                report_text += "🏷️ СТАТИСТИКА ПО КАТЕГОРИЯМ: нет данных\n\n"
            
            # Salon statistics
            if report_data.salon_stats:
                report_text += "🏪 СТАТИСТИКА ПО САЛОНАМ:\n"
                for salon, count in list(report_data.salon_stats.items())[:5]:
                    report_text += f"• {salon}: {count} загрузок\n"
                report_text += "\n"
            else:
                report_text += "🏪 СТАТИСТИКА ПО САЛОНАМ: нет данных\n\n"
            
            # Footer
            report_text += f"📅 Отчет за: {report_data.period_start} - {report_data.period_end}\n"
            report_text += f"⏰ Создан: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            
            return report_text
            
        except Exception as e:
            logger.error(f"Error formatting report: {e}")
            return f"❌ Ошибка при формировании отчета за {calendar.month_name[report_data.month]} {report_data.year}"
    
    def _get_score_emoji(self, score: int) -> str:
        """Get emoji based on score"""
        if score >= 15:
            return "🏆"
        elif score >= 10:
            return "🥇"
        elif score >= 5:
            return "🥈"
        elif score >= 1:
            return "🥉"
        else:
            return "📊"
    
    async def send_monthly_report(self, chat_id: int, month: Optional[int] = None, year: Optional[int] = None) -> bool:
        """Send monthly report to specified chat"""
        try:
            if not self.bot:
                logger.error("Bot instance not provided, cannot send report")
                return False
            
            # Use previous month if not specified
            if month is None or year is None:
                now = datetime.now()
                if now.month == 1:
                    month = 12
                    year = now.year - 1
                else:
                    month = now.month - 1
                    year = now.year
            
            logger.info(f"Sending monthly report for {month}/{year} to chat {chat_id}")
            
            # Generate report
            report_data = await self.generate_monthly_report(year, month)
            
            # Format report
            report_text = self.format_monthly_report(report_data)
            
            # Send report
            await self.bot.send_message(chat_id=chat_id, text=report_text)
            
            logger.info(f"Monthly report sent successfully to chat {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending monthly report: {e}")
            try:
                # Send error message
                error_msg = f"❌ Ошибка при генерации месячного отчета:\n{str(e)}"
                await self.bot.send_message(chat_id=chat_id, text=error_msg)
            except:
                pass
            return False
    
    async def send_auto_monthly_report(self) -> bool:
        """Send automatic monthly report to admin chat"""
        try:
            admin_chat_id = settings.ADMIN_CHAT_ID
            return await self.send_monthly_report(admin_chat_id)
        except Exception as e:
            logger.error(f"Error sending automatic monthly report: {e}")
            return False
    
    async def get_detailed_report(self, month: int, year: int) -> str:
        """Get detailed monthly report with more information"""
        try:
            report_data = await self.generate_monthly_report(year, month)
            
            # Start with basic report
            detailed_text = self.format_monthly_report(report_data)
            
            if report_data.top_employees:
                detailed_text += "\n\n📋 ПОДРОБНАЯ СТАТИСТИКА СОТРУДНИКОВ:\n"
                for i, employee in enumerate(report_data.top_employees, 1):
                    category = employee.get('master_category') or "Не указана"
                    detailed_text += (f"{i}. {employee['name']} ({employee['salon']}, {category})\n"
                                    f"   📸 Фото: {employee['photos']} | "
                                    f"🎥 Видео: {employee['videos']} | "
                                    f"⭐ Баллы: {employee['score']}\n")
            
            return detailed_text
            
        except Exception as e:
            logger.error(f"Error generating detailed report: {e}")
            return f"❌ Ошибка при генерации подробного отчета за {calendar.month_name[month]} {year}"

# Factory function for easy instantiation
async def create_report_generator(bot=None) -> MonthlyReportGenerator:
    """Create and initialize report generator"""
    try:
        sheets_service = GoogleSheetsService()
        await sheets_service.initialize()
        return MonthlyReportGenerator(sheets_service, bot)
    except Exception as e:
        logger.error(f"Error creating report generator: {e}")
        raise

# Export classes and functions
__all__ = ["MonthlyReportGenerator", "MonthlyReportData", "create_report_generator"]
