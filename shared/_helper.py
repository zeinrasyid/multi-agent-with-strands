from twilio.rest import Client
import os, logging, re, yaml
from typing import Any, Dict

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

def sanitize_response(response:Any) -> str:
    # Regex pattern to match anything between <...> and </...>
    pattern = r'</?[\w]+>.*?</?[\w]+>'
    clean = re.sub(pattern, '', response.message['content'][0]['text'])
    # Convert **bold** → *bold*
    clean = re.sub(r"\*\*(.*?)\*\*", r"*\1*", clean)
    # Remove markdown links [text](url) → text: url
    clean = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1: \2", clean)
    # Strip unsupported list bullets ("- " or numbered lists)
    clean = re.sub(r"^\s*[-*]\s*", "- ", clean, flags=re.MULTILINE)
    return clean

def load_configs(config_path:str) -> Dict:
    with open(config_path, 'r') as f:
        full_config = yaml.safe_load(f)
    return full_config