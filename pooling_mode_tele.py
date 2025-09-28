import os, time, logging, requests
from agents.agents import web_agent
from shared._helper import sanitize_response, prepare_content_block

logging.basicConfig(
    format='[%(asctime)s] %(levelname)s - %(message)s', level=logging.INFO
)
logger = logging.getLogger(__name__)

# === Setup Telegram Bot ===
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"


def send_telegram_message(chat_id, text):
    """Kirim pesan ke user Telegram"""
    url = f"{BASE_URL}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    r = requests.post(url, json=payload)
    if not r.ok:
        logger.error(f"Failed send_message: {r.text}")


def main():
    logger.info("🤖 Telegram bot with Strands Agent is running (polling mode)...")
    offset = None

    while True:
        try:
            url = f"{BASE_URL}/getUpdates"
            params = {"timeout": 20, "offset": offset}
            resp = requests.get(url, params=params, timeout=30).json()

            if "result" in resp:
                for update in resp["result"]:
                    offset = update["update_id"] + 1

                    if "message" not in update:
                        continue

                    chat_id = update["message"]["chat"]["id"]
                    text = update["message"].get("text", "").strip()
                    logger.info(f"📩 From {chat_id}: {text}")

                    if not text:
                        send_telegram_message(chat_id, "Saya hanya bisa membaca teks untuk sekarang 🙏")
                        continue

                    # 🔗 Integrasi ke agent (sama dengan Twilio case)
                    question = prepare_content_block(message=text, num_media=0, medias={})
                    agent = web_agent(chat_id)

                    try:
                        response = agent(question)
                        reply_text = sanitize_response(response)
                        logger.info(f"Reply: {reply_text}")
                        send_telegram_message(chat_id, reply_text)
                    except Exception as e:
                        logger.exception("Agent error")
                        send_telegram_message(chat_id, "⚠️ Error: " + str(e))

        except Exception as e:
            logger.error(f"Polling error: {e}")
            time.sleep(5)  # tunggu sebentar sebelum retry


if __name__ == "__main__":
    main()
