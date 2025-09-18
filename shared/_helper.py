from twilio.rest import Client
import os, logging

logging.basicConfig(format='[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_client = Client(account_sid, auth_token)
def send_whatsapp_message(to:str, body:str) -> None:
    max_len = 1500
    # Split into chunks of <= 1500
    if len(body) <= max_len:
        twilio_client.messages.create(
            from_="whatsapp:+14155238886",
            to=to,
            body=body
        )
        return
    else:
        logger.info("Message too long, splitting into chunks...")
        chunks = [body[i:i+max_len] for i in range(0, len(body), max_len)]
        total_parts = len(chunks)

        for idx, chunk in enumerate(chunks, start=1):
            numbered_chunk = f"(Part {idx}/{total_parts})\n{chunk}"
            twilio_client.messages.create(
                from_="whatsapp:+14155238886",  # your Twilio sandbox number
                to=to,
                body=numbered_chunk
            )