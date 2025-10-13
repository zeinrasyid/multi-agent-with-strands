import os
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
print(TELEGRAM_TOKEN)

# === Command Handlers ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Halo Aku AI Agent yang dikembangkan oleh Metrodata 👋! Silahkan kirim pertanyaanmu.")

# === Message Handler ===
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    content, multimodal = await content_block_telegram(update)
    user = update.message.from_user
    username = user.username
    user_id = user.id
    logger.info(f"Received from {username}: ...")
    # pass

    try:
        agent = orchestration_agent(session_id=f"telegram_{user_id}",username=username,multimodal=multimodal)
        response = agent(content)
        response = sanitize_response(response)
        await reply_telegram(update=update,agent_response=response)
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