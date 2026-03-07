#!/usr/bin/env python3
"""
Channel Giveaway Bot
Entry point utama.
"""

import logging
from telegram.ext import Application
from config import BOT_TOKEN, LOG_FILE
from database import init_db
from handlers import get_handlers

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    # Inisialisasi database
    init_db()
    logger.info("Database initialized.")

    # Buat aplikasi
    application = Application.builder().token(BOT_TOKEN).build()

    # Daftarkan semua handler
    for handler in get_handlers():
        application.add_handler(handler)

    # Jalankan bot
    logger.info("Bot started polling...")
    application.run_polling()

if __name__ == '__main__':
    main()
