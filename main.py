#!/usr/bin/env python3
"""
Serebro Telegram Bot - Main Application Entry Point

Production-ready Telegram bot for beauty salon chain "Serebro"
Handles media uploads, salon selection, and statistics with Google Sheets integration.

Author: Claude AI (Anthropic)
Version: 1.0 Production Ready
Date: August 2025
"""

import asyncio
import logging
import sys
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

# Local imports
from config.settings import settings
from handlers import start, media
from utils.logging_config import setup_logging, BotLoggers


async def main():
    """Main application entry point"""
    
    # Setup logging
    setup_logging()
    logger = BotLoggers.get_main_logger()
    
    logger.info("🤖 Starting Serebro Telegram Bot...")
    logger.info(f"📊 Environment: {getattr(settings, 'ENVIRONMENT', 'production')}")
    
    # Validate required settings
    if not settings.BOT_TOKEN:
        logger.error("❌ BOT_TOKEN is not set in environment variables")
        sys.exit(1)
    
    if not settings.GOOGLE_SPREADSHEET_ID:
        logger.error("❌ GOOGLE_SPREADSHEET_ID is not set in environment variables")
        sys.exit(1)
    
    # Check for service account file
    service_account_path = Path("service_account.json")
    if not service_account_path.exists():
        logger.error("❌ service_account.json file not found")
        logger.error("   Please add Google Service Account credentials file")
        sys.exit(1)
    
    # Initialize bot and dispatcher
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    # Use MemoryStorage for simplicity (for production consider Redis)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Register handlers
    dp.include_router(start.router)
    dp.include_router(media.router)
    
    logger.info("✅ Handlers registered successfully")
    
    try:
        # Test bot token
        bot_info = await bot.get_me()
        logger.info(f"🤖 Bot info: @{bot_info.username} ({bot_info.first_name})")
        
        # Start polling
        logger.info("🚀 Starting bot polling...")
        await dp.start_polling(bot)
        
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")
        sys.exit(1)
    
    finally:
        # Cleanup
        await bot.session.close()
        logger.info("🛑 Bot stopped")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except Exception as e:
        print(f"💥 Fatal error: {e}")
        sys.exit(1)