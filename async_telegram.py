import os
import asyncio
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, filters
)
from agents.orchastrator import orchestration_agent
from shared._helper import (
    sanitize_response, content_block_telegram,
    logger, reply_telegram
)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

# Dictionary to store per-user locks
user_locks = {}

def get_user_lock(username: str) -> asyncio.Lock:
    """Return an asyncio lock specific to the user."""
    if username not in user_locks:
        user_locks[username] = asyncio.Lock()
    return user_locks[username]

# === Command Handlers ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hi Aku Kaia 👋, sebuah Telegram Assistant! Ada yang bisa ku bantu?")

# === Message Handler ===
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    content, multimodal = await content_block_telegram(update)
    user = update.message.from_user
    username = user.username or str(user.id)  # fallback if username not set

    logger.info(f"Received from {username}: {content}")

    user_lock = get_user_lock(username)

    # Each user runs their messages sequentially to avoid session race conditions
    async with user_lock:
        try:
            agent = orchestration_agent(session_id=username, multimodal=multimodal)

            # Run blocking logic safely in a thread
            response = await asyncio.to_thread(agent, content)
            response = sanitize_response(response, supervisor=True)

            await reply_telegram(update=update, agent_response=response)
        except Exception as e:
            logger.exception("Error saat memproses agent")
            await update.message.reply_text(f"Terjadi error: {str(e)}")

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL, handle_message))

    logger.info("Bot Telegram jalan 🚀...")
    app.run_polling()

if __name__ == "__main__":
    main()
