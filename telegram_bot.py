# -*- coding: utf-8 -*-
import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.error import Conflict
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from core import get_bot_reply

# Load environment variables
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")

# Setup logging sederhana untuk melihat error di Railway Logs
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

logger = logging.getLogger(__name__)

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler untuk error yang terjadi saat processing update"""
    logger.error(msg="Exception while handling an update:", exc_info=context.error)
    if isinstance(context.error, Conflict):
        logger.error("Conflict detected: terminated by other getUpdates request. Stopping application.")
        await context.application.stop()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk perintah /start"""
    await update.message.reply_text(
        "Halo 👋 Selamat datang di Vivian Collection\n"
        "Silakan tanyakan jam operasional, cara order, alamat, atau produk kami 😊"
    )

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk merespon pesan teks"""
    user_text = update.message.text
    logger.info(f"Pesan diterima: {user_text}")
    if user_text:
        reply = get_bot_reply(user_text)
        logger.info(f"Balasan: {reply}")
        await update.message.reply_text(reply)

if __name__ == "__main__":
    if not TOKEN:
        print("CRITICAL ERROR: TELEGRAM_TOKEN tidak ditemukan di environment variables!")
    else:
        # Inisialisasi aplikasi (v20.7)
        application = ApplicationBuilder().token(TOKEN).build()

        # Tambahkan handler
        application.add_handler(CommandHandler("start", start))
        application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), chat))
        application.add_error_handler(error_handler)
        
        # Jika di Railway, gunakan polling
        if os.getenv("RAILWAY_PROJECT_ID"):
            print("Bot berjalan di Railway dengan polling (v20.7)...")
            try:
                application.run_polling()
            except Exception as e:
                logger.error(f"Error saat polling: {e}")
                print("Error saat polling, coba restart aplikasi.")
        else:
            # Lokal, gunakan webhook jika ada URL, atau polling dengan handling error
            webhook_url = os.getenv("WEBHOOK_URL")
            if webhook_url:
                print("Bot berjalan lokal dengan webhook (v20.7)...")
                application.run_webhook(
                    listen="0.0.0.0",
                    port=int(os.getenv("PORT", 8443)),
                    url_path="telegram_webhook",
                    webhook_url=webhook_url
                )
            else:
                print("Bot berjalan lokal dengan polling (v20.7). WARNING: Pastikan tidak ada instance Railway yang berjalan.")
                try:
                    application.run_polling()
                except Conflict as e:
                    logger.error(f"Konflik polling: {e}")
                    print("Konflik dengan instance lain (mungkin Railway). Bot lokal tidak akan berjalan. Stop Railway atau gunakan webhook.")
                except Exception as e:
                    logger.error(f"Error lain saat polling lokal: {e}")
                    print("Error polling lokal.")
