# from twilio.rest import Client
import os, logging, re, yaml, requests, base64, re, json, io
from typing import Any, Dict, List, Optional, Literal, Tuple
# from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
from telegram import Update

load_dotenv()

logging.basicConfig(format='[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

async def reply_telegram(update:Update, agent_response:str, max_len:int = 4000) -> None:
    response = json.loads(agent_response)
    modality = response.get('modality_answer')
    text = response.get('text')

    if modality == 'text':
        _len = len(text)
        if _len <= max_len:
            await update.message.reply_text(text)
        else:
            chunks = chunk_text(text,_len)
            total_parts = len(chunks)
            for idx, chunk in enumerate(chunks, start=1):
                numbered_chunk = f"(Part {idx}/{total_parts})\n{chunk}"
                await update.message.reply_text(numbered_chunk)
    elif modality == 'audio':
        job_id = response.get('TTS_request_id')
        audio_bytes = query_tts_result(job_id)
        if audio_bytes:
            await update.message.reply_voice(
                voice=io.BytesIO(audio_bytes),
                filename="voice_AI.ogg"
            )
            # if want to send audio by attachment, using reply_audio
        else:
            await update.message.reply_text('Maaf, terdapat error ketika mengirim audio. Saya kirim pake text dulu ya!')
            _len = len(text)
            if _len <= max_len:
                await update.message.reply_text(text)
            else:
                chunks = chunk_text(text,_len)
                total_parts = len(chunks)
                for idx, chunk in enumerate(chunks, start=1):
                    numbered_chunk = f"(Part {idx}/{total_parts})\n{chunk}"
                    await update.message.reply_text(numbered_chunk)
    elif modality == 'image':
        await update.message.reply_text('contoh kirim image!')
        # belum siapin untuk kirim image
    return

def chunk_text(text:str, _len:int,max_len:int = 4000) -> List:
    logger.info("Message too long, splitting into chunks...")
    chunks = [text[i:i+max_len] for i in range(0, _len, max_len)]
    return chunks



async def content_block_telegram(update:Update, multimodal:bool = False) -> Tuple[List,bool]:
    text = update.message.text
    photo = update.message.photo
    # documents = update.message.document
    # videos = update.message.video
    # audios = update.message.audio

    content = []
    if text:
        content.append({"text": text})
    if photo:
        caption = update.message.caption
        if caption:
            content.append({"text": caption})
        file = await photo[-1].get_file()
        photo_bytes = await file.download_as_bytearray()
        content.append(
            {"image": {"format": "jpeg", "source": {"bytes": bytes(photo_bytes)}}}
        )
        multimodal = True

    # if documents:
    #     doc_file = await documents.get_file()
    #     doc_bytes = await doc_file.download_as_bytearray()
    #     content.append({"file": {"filename": documents.file_name, "bytes": doc_bytes}})

    # if videos:
    #     vid_file = await videos.get_file()
    #     vid_bytes = await vid_file.download_as_bytearray()
    #     content.append({"video": {"format": "mp4", "source": {"bytes": vid_bytes}}})

    # if audios:
    #     aud_file = await audios.get_file()
    #     aud_bytes = await aud_file.download_as_bytearray()
    #     content.append({"audio": {"format": "mp3", "source": {"bytes": aud_bytes}}})
    return content, multimodal

def query_tts_result(job_id: str) -> Optional[bytes]:
    url = "https://api.prosa.ai/v2/speech/tts"
    api_key = os.getenv("PROSA_API")
    response = requests.get(url + "/" + job_id, headers={
        "x-api-key": api_key
    })

    if response.status_code == 200:
        job = response.json()

        status = job["status"]

        if status == "complete":
            audio_bytes = base64.b64decode(job["result"]["data"])
            return audio_bytes
    return

    # if job["status"] == "complete":
    #     job_id = job["job_id"]
    #     # audio_bytes = base64.b64decode(job["result"]["data"])
    #     # with open(filename, "wb") as f:
    #     #     f.write(audio)
    #     return job_id
    # else:
    #     raise Exception(f"Failed to generate audio: {job}")

def sanitize_response_v2(response:Any, supervisor:bool = True) -> str:
    raw = response.message['content'][0]['text']
    if supervisor:
        # only take between {}
        clean = re.search(r'{.*}', raw, re.DOTALL).group(0)
        clean = re.sub(
        r'("text":\s*")(.*?)(")',
        lambda m: m.group(1) + m.group(2).replace("\n", "\\\\n") + m.group(3),
        clean,
        flags=re.DOTALL
        )
    else:
        # Regex pattern to match anything between <...> and </...>
        # pattern = r'</?[\w]+>.*?</?[\w]+>'
        clean = re.sub(r'<[^>]+>.*?</[^>]+>', '', raw, flags=re.DOTALL)
        logger.info('clean <think>')
    return clean.strip()

def load_configs(config_path:str) -> Dict:
    with open(config_path, 'r') as f:
        full_config = yaml.safe_load(f)
    return full_config











# ======================== UNUSED ========================

# account_sid = os.getenv("TWILIO_ACCOUNT_SID")
# auth_token = os.getenv("TWILIO_AUTH_TOKEN")
# twilio_client = Client(account_sid, auth_token)

# def send_whatsapp_message(to:str, body:str) -> None:
#     max_len = 1500
#     # Split into chunks of <= 1500
#     if len(body) <= max_len:
#         twilio_client.messages.create(
#             from_="whatsapp:+14155238886",
#             to=to,
#             body=body
#         )
#     else:
#         logger.info("Message too long, splitting into chunks...")
#         chunks = [body[i:i+max_len] for i in range(0, len(body), max_len)]
#         total_parts = len(chunks)

#         for idx, chunk in enumerate(chunks, start=1):
#             numbered_chunk = f"(Part {idx}/{total_parts})\n{chunk}"
#             twilio_client.messages.create(
#                 from_="whatsapp:+14155238886",  # Twilio sandbox number
#                 to=to,
#                 body=numbered_chunk
#             )

# def download_media(media_url:str, media_type:str) -> bytes:
#     resp = requests.get(
#         media_url,
#         auth=HTTPBasicAuth(account_sid or '', auth_token or '')
#     )
#     if resp.status_code == 200:
#         return resp.content
#     else:
#         raise Exception(f"Failed to download media: {resp.status_code} {resp.text}")

# def prepare_content_block(message:str, num_media:int, medias:Dict) -> List:
#     content: List[Any] = [{"text": message}]
#     if num_media == 0:
#         return content
#     else:
#         for i in range(max(num_media,3)):
#             media_url = medias.get(f"MediaUrl{i}","")
#             media_type = medias.get(f"MediaContentType{i}","")
#             try:
#                 media_bytes = download_media(media_url, media_type)
#                 if 'image' in media_type:
#                     content.append({"image": {"format": "jpeg", "source": {"bytes": media_bytes}}})
#                 elif 'video' in media_type:
#                     content.append({"video": {"format": "mp4", "source": {"bytes": media_bytes}}})
#                 elif 'audio' in media_type:
#                     content.append({"audio": {"format": "mp3", "source": {"bytes": media_bytes}}})
#                 else:
#                     logger.info(f"Unsupported media type: {media_type}")
#             except:
#                 logger.info(f"Failed to download media: {media_url}")
#                 pass
#         return content

# def split_message(
#         body:str,
#         channel:Literal["telegram", "whatsapp"] = "telegram",
#         max_len:Literal[4000, 1500] = 4000
# ) -> Tuple[List[str],int]:
#     if channel == "whatsapp":
#         max_len = 1500
#     if len(body) > max_len:
#         logger.info("Message too long, splitting into chunks...")
#         chunks = [body[i:i+max_len] for i in range(0, len(body), max_len)]
#         total_parts = len(chunks)
#         return chunks, total_parts
#     return [body], 1

def is_audio_request(text: str) -> bool:
    text = text.lower()

    # daftar frasa yang menunjukkan PERMINTAAN audio
    trigger_phrases = [
        "jawab dengan audio"
    ]

    return any(phrase in text for phrase in trigger_phrases)

# def async_TTS_model(text:str, filename:str, audio_format:str = "opus") -> str:
#     url = "https://api.prosa.ai/v2/speech/tts"
#     api_key = os.getenv("PROSA_API")
#     payload = {
#         "config": {
#             "model": "tts-kinanti-gentle",
#             "wait": False,
#             "audio_format": audio_format
#         },
#         "request": {
#             "text": text
#         }
#     }
#     response = requests.post(url, json=payload, headers={
#         "x-api-key": api_key
#     })
#     job = response.json()
#     job_id = job["job_id"]
#     return job_id


def TTS_model(text:str, filename:str, audio_format:str = "opus") -> bytes:
    url = "https://api.prosa.ai/v2/speech/tts"
    api_key = os.getenv("PROSA_API")
    payload = {
        "config": {
            "model": "tts-kinanti-gentle",
            "wait": True,  # Blocks the request until the execution is finished
            "audio_format": audio_format
        },
        "request": {
            "text": text
        }
    }
    response = requests.post(url, json=payload, headers={
        "x-api-key": api_key
    })
    job = response.json()
    if job["status"] == "complete":
        audio_bytes = base64.b64decode(job["result"]["data"])
        # with open(filename, "wb") as f:
        #     f.write(audio)
        return audio_bytes
    else:
        raise Exception(f"Failed to generate audio: {job}")

def split_and_merge_sentences(text: str, max_len: int = 280) -> list[str]:
    # 1. Split per kalimat
    sentences = re.split(r'(?<=[.!?:])\s+', text)
    chunks, current = [], ""

    # 2. Gabungkan kalimat sampai hampir max_len
    for s in sentences:
        # logger.info(f"Splitting sentence: {s}.\ntotal: {len(s)}")
        # logger.info(f"Current sentence: {current}.\ntotal: {len(current)}")
        if len(current) + len(s) + 1 <= max_len:
            # logger.info(f"masuk if")
            current += (" " if current else "") + s
        else:
            # logger.info(f"masuk else")
            chunks.append(current.strip())
            current = s
    if current:
        chunks.append(current.strip())

    return chunks

def clean_for_tts(text: str) -> str:
    num_to_word = {
        "1.": "Pertama,",
        "2.": "Kedua,",
        "3.": "Ketiga,",
        "4.": "Keempat,",
        "5.": "Kelima,",
        "6.": "Keenam,",
        "7.": "Ketujuh,",
        "8.": "Kedelapan,",
        "9.": "Kesembilan,",
        "10.": "Kesepuluh,"
    }
    for num, word in num_to_word.items():
        text = re.sub(rf"\b{re.escape(num)}\s*", f"{word} ", text)

    text = re.sub(r"\s*\n\s*", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    text = text.replace("Jawab dengan audio.", "")

    return text.strip()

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
    return clean.strip()