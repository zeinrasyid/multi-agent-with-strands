import os, io
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, filters
)
from agents.agents import web_agent
from shared._helper import (
    sanitize_response, content_block_telegram,
    logger, is_audio_request, TTS_model,
    clean_for_tts, split_and_merge_sentences
)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
print(TELEGRAM_TOKEN)

# # === Command Handlers ===
# async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     await update.message.reply_text("Halo Aku AI Agent yang dikembangkan oleh Metrodata 👋! Silahkan kirim pertanyaanmu.")

# # === Message Handler ===
# async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     content = await content_block_telegram(update)
#     user = update.message.from_user
#     username = user.username
#     user_id = user.id
#     logger.info(f"Received from {username}: ...")

#     try:
#         # pass
#         agent = web_agent(session_id=f"telegram_{user_id}",username=username)
#         response = agent(content)
#         reply_text = sanitize_response(response)
        
#         # split reply if needed
#         max_len = 4000
#         _len = len(reply_text)

#         if is_audio_request(reply_text):
#             logger.info("Audio request detected, call TTS model...")
#             clean = clean_for_tts(reply_text)
#             chunked = split_and_merge_sentences(clean)
#             for i in chunked:
#                 try:
#                     audio_bytes = TTS_model(i, f"{user_id}.opus")
#                     await update.message.reply_voice(
#                         voice=io.BytesIO(audio_bytes),
#                         filename="reply.ogg"
#                     )
#                 except Exception as e:
#                     logger.exception("Error saat memanggil TTS model")
#                     await update.message.reply_text(f"Terjadi error: {str(e)}. Saya akan jawab dengan text saja ya.")
#                 # return

#             # audio_file = response.message['content'][0]['audio']['source']['bytes']
#             # await update.message.reply_audio(audio_file)
#         else:
#             if _len <= max_len:
#                 await update.message.reply_text(reply_text)
#             else:
#                 logger.info("Message too long, splitting into chunks...")
#                 chunks = [reply_text[i:i+max_len] for i in range(0, _len, max_len)]
#                 total_parts = len(chunks)

#                 for idx, chunk in enumerate(chunks, start=1):
#                     numbered_chunk = f"(Part {idx}/{total_parts})\n{chunk}"
#                     await update.message.reply_text(numbered_chunk)
#     except Exception as e:
#         logger.exception("Error saat memproses agent")
#         await update.message.reply_text(f"Terjadi error: {str(e)}")


# def main():
#     app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

#     app.add_handler(CommandHandler("start", start))
#     app.add_handler(MessageHandler(filters.ALL, handle_message))

#     logger.info("Bot Telegram jalan 🚀...")
#     app.run_polling()


# if __name__ == "__main__":
#     main()