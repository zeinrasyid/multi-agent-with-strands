# app_async.py
import os
import threading
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
from agent_factory import make_agent

TW_SID = os.getenv("TWILIO_ACCOUNT_SID")
TW_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TW_FROM = os.getenv("TWILIO_WHATSAPP_FROM")  # e.g. 'whatsapp:+1415xxx' (your Twilio number)

client = Client(TW_SID, TW_TOKEN)
agent = make_agent()

def background_reply(to_whatsapp, user_text):
    try:
        res = agent(user_text)
        reply_text = res if isinstance(res, str) else str(res)
    except Exception as e:
        reply_text = "Agent error: " + str(e)

    client.messages.create(
        body=reply_text,
        from_=TW_FROM,
        to=to_whatsapp
    )

app = Flask(__name__)

@app.route("/whatsapp", methods=["POST"])
def webhook():
    incoming = request.values.get("Body", "").strip()
    from_no = request.values.get("From")
    # Immediately acknowledge to Twilio
    resp = MessagingResponse()
    resp.message("Got your message — I'm thinking and will reply shortly.")
    # Start background worker (dev). Use Celery, AWS SQS/Lambda in prod.
    thread = threading.Thread(target=background_reply, args=(from_no, incoming), daemon=True)
    thread.start()
    return str(resp), 200
