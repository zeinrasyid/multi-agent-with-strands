# app_sync.py
import os
from flask import Flask, request, abort
from twilio.twiml.messaging_response import MessagingResponse
from agents.agents import dummy_agent

app = Flask(__name__)

# Create single agent (shared). For quick testing only.
agent = dummy_agent()

@app.route("/whatsapp", methods=["POST"])
def whatsapp_inbound():
    incoming = request.values.get("Body", "").strip()
    from_no = request.values.get("From", "")  # e.g. 'whatsapp:+12345'
    if not incoming:
        abort(400)

    # Call your Strands agent synchronously
    try:
        response_obj = agent(incoming)   # returns the agent result (string-like)
        reply_text = response_obj if isinstance(response_obj, str) else str(response_obj)
    except Exception as e:
        reply_text = "Error generating reply: " + str(e)

    tw_resp = MessagingResponse()
    tw_resp.message(reply_text)
    return str(tw_resp), 200
