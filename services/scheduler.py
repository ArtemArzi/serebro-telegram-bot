"""
Task Scheduler for Serebro Telegram Bot
Handles automatic monthly report generation and other scheduled tasks
"""
import asyncio
from datetime import datetime, timedelta
from typing import Optional, Callable, Any

from config.settings import settings
from utils.logging_config import BotLoggers
from services.report_generator import create_report_generator

logger = BotLoggers.get_service_logger("scheduler")

class TaskScheduler:
    """Service for scheduling and running periodic tasks"""
    
    def __init__(self, bot=None):
        self.bot = bot
        self.running = False
        self.tasks = []
        
    async def start(self):
        """Start the scheduler"""
        if self.running:
            logger.warning("Scheduler is already running")
            return
            
        self.running = True
        logger.info("Task scheduler started")
        
        # Start the main scheduler loop
        asyncio.create_task(self._scheduler_loop())
        
        # Schedule monthly report task
        await self._schedule_monthly_reports()
    
    async def stop(self):
        """Stop the scheduler"""
        self.running = False
        
        # Cancel all running tasks
        for task in self.tasks:
            if not task.done():
                task.cancel()
        
        logger.info("Task scheduler stopped")
    
    async def _scheduler_loop(self):
        """Main scheduler loop that runs continuously"""
        try:
            while self.running:
                current_time = datetime.now()
                
                # Check for monthly report on the 1st of each month at 9:00 AM
                if (current_time.day == 1 and 
                    current_time.hour == 9 and 
                    current_time.minute == 0):
                    
                    logger.info("Triggering automatic monthly report")
                    await self._send_automatic_monthly_report()
                
                # Sleep for 1 minute before next check
                await asyncio.sleep(60)
                
        except asyncio.CancelledError:
            logger.info("Scheduler loop cancelled")
        except Exception as e:
            logger.error(f"Error in scheduler loop: {e}")
    
    async def _schedule_monthly_reports(self):
        """Schedule monthly report generation"""
        logger.info("Monthly report task scheduled for 1st day of each month at 9:00 AM")
    
    async def _send_automatic_monthly_report(self):
        """Send automatic monthly report to admin"""
        try:
            if not self.bot:
                logger.error("Bot instance not available for automatic report")
                return
            
            logger.info("Generating automatic monthly report")
            
            # Create report generator
            report_generator = await create_report_generator(self.bot)
            
            # Send report to admin chat
            success = await report_generator.send_auto_monthly_report()
            
            if success:
                logger.info("Automatic monthly report sent successfully")
            else:
                logger.error("Failed to send automatic monthly report")
                
        except Exception as e:
            logger.error(f"Error sending automatic monthly report: {e}")
            
            # Try to send error notification to admin
            try:
                error_msg = f"❌ Ошибка автоматической генерации месячного отчета:\n{str(e)}"
                await self.bot.send_message(chat_id=settings.ADMIN_CHAT_ID, text=error_msg)
            except:
                logger.error("Failed to send error notification to admin")
    
    async def schedule_task(self, 
                           func: Callable,
                           delay_seconds: float,
                           *args, **kwargs) -> asyncio.Task:
        """Schedule a one-time task"""
        async def delayed_task():
            await asyncio.sleep(delay_seconds)
            try:
                await func(*args, **kwargs)
            except Exception as e:
                logger.error(f"Error in scheduled task {func.__name__}: {e}")
        
        task = asyncio.create_task(delayed_task())
        self.tasks.append(task)
        return task
    
    async def schedule_daily_task(self, 
                                 func: Callable,
                                 hour: int,
                                 minute: int = 0,
                                 *args, **kwargs):
        """Schedule a daily recurring task"""
        async def daily_task():
            while self.running:
                now = datetime.now()
                
                # Calculate next execution time
                next_run = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                
                # If the time has already passed today, schedule for tomorrow
                if next_run <= now:
                    next_run += timedelta(days=1)
                
                # Wait until the scheduled time
                wait_seconds = (next_run - now).total_seconds()
                await asyncio.sleep(wait_seconds)
                
                # Execute the task
                try:
                    await func(*args, **kwargs)
                except Exception as e:
                    logger.error(f"Error in daily task {func.__name__}: {e}")
        
        task = asyncio.create_task(daily_task())
        self.tasks.append(task)
        return task
    
    async def schedule_monthly_task(self, 
                                   func: Callable,
                                   day: int,
                                   hour: int,
                                   minute: int = 0,
                                   *args, **kwargs):
        """Schedule a monthly recurring task"""
        async def monthly_task():
            while self.running:
                now = datetime.now()
                
                # Calculate next execution time
                if now.day < day or (now.day == day and now.hour < hour) or \
                   (now.day == day and now.hour == hour and now.minute < minute):
                    # This month
                    next_run = now.replace(day=day, hour=hour, minute=minute, second=0, microsecond=0)
                else:
                    # Next month
                    if now.month == 12:
                        next_run = now.replace(year=now.year + 1, month=1, day=day, 
                                             hour=hour, minute=minute, second=0, microsecond=0)
                    else:
                        next_run = now.replace(month=now.month + 1, day=day,
                                             hour=hour, minute=minute, second=0, microsecond=0)
                
                # Wait until the scheduled time
                wait_seconds = (next_run - now).total_seconds()
                logger.info(f"Next monthly task '{func.__name__}' scheduled for {next_run}")
                await asyncio.sleep(wait_seconds)
                
                # Execute the task
                try:
                    await func(*args, **kwargs)
                except Exception as e:
                    logger.error(f"Error in monthly task {func.__name__}: {e}")
        
        task = asyncio.create_task(monthly_task())
        self.tasks.append(task)
        return task
    
    async def test_monthly_report(self):
        """Test monthly report generation (for testing purposes)"""
        try:
            logger.info("Testing monthly report generation")
            await self._send_automatic_monthly_report()
        except Exception as e:
            logger.error(f"Error testing monthly report: {e}")

class MonthlyReportScheduler:
    """Specialized scheduler for monthly reports"""
    
    def __init__(self, bot=None):
        self.bot = bot
        self.scheduler = TaskScheduler(bot)
    
    async def start(self):
        """Start monthly report scheduling"""
        await self.scheduler.start()
        
        # Schedule monthly report for 1st day of each month at 9:00 AM
        await self.scheduler.schedule_monthly_task(
            self._generate_monthly_report,
            day=1,
            hour=9,
            minute=0
        )
        
        logger.info("Monthly report scheduler started - reports will be sent on 1st of each month at 9:00 AM")
    
    async def stop(self):
        """Stop monthly report scheduling"""
        await self.scheduler.stop()
    
    async def _generate_monthly_report(self):
        """Generate and send monthly report"""
        try:
            logger.info("Automatic monthly report triggered")
            
            if not self.bot:
                logger.error("Bot instance not available")
                return
            
            # Create report generator
            report_generator = await create_report_generator(self.bot)
            
            # Send report to admin
            success = await report_generator.send_auto_monthly_report()
            
            if success:
                logger.info("Automatic monthly report sent successfully to admin")
            else:
                logger.error("Failed to send automatic monthly report")
        
        except Exception as e:
            logger.error(f"Error in automatic monthly report generation: {e}")
    
    async def send_test_report(self):
        """Send test monthly report immediately"""
        await self._generate_monthly_report()

# Factory function
async def create_monthly_scheduler(bot=None) -> MonthlyReportScheduler:
    """Create and start monthly report scheduler"""
    scheduler = MonthlyReportScheduler(bot)
    await scheduler.start()
    return scheduler

# Export classes
__all__ = ["TaskScheduler", "MonthlyReportScheduler", "create_monthly_scheduler"]