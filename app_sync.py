# app_sync.py
import os, logging
from flask import Flask, request, abort
from twilio.twiml.messaging_response import MessagingResponse
from agents.agents import dummy_agent
from shared.utils_models import sanitize_response

logging.basicConfig(format='[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Create single agent (shared). For quick testing only.
agent = dummy_agent()

@app.route("/whatsapp", methods=["POST"])
def whatsapp_inbound():
    incoming = request.values.get("Body", "").strip()
    from_no = request.values.get("From", "")  # e.g. 'whatsapp:+12345'
    logger.info(f"Received message from {from_no}: {incoming}")
    if not incoming:
        # abort(400)
        resp = MessagingResponse()
        resp.message("I didn't receive any text — send me something!")
        return str(resp)

    # Call your Strands agent synchronously
    try:
        response = agent(incoming)
        reply_text = sanitize_response(response)
    except Exception as e:
        reply_text = "Error generating reply: " + str(e)

    tw_resp = MessagingResponse()
    tw_resp.message(reply_text)
    return str(tw_resp), 200

if __name__ == "__main__":
    app.run(port=8000, debug=True)


# ==========

# from flask import Flask, request
# from twilio.twiml.messaging_response import MessagingResponse
# from your_module import agent3   # import your agent

# app = Flask(__name__)

# @app.route("/whatsapp", methods=["POST"])
# def whatsapp_webhook():
#     incoming_text = request.form.get("Body", "").strip()
#     from_number = request.form.get("From")

#     # Run your agent with the incoming text
#     result = agent3(incoming_text)

#     # Find the assistant's last message
#     reply_text = None
#     for msg in reversed(agent3.messages):
#         if msg.get("role") == "assistant":
#             for block in msg.get("content", []):
#                 if "text" in block and block["text"].strip():
#                     reply_text = block["text"]
#                     break
#         if reply_text:
#             break

#     if not reply_text:
#         reply_text = "Maaf, saya tidak bisa merespon sekarang."

#     # Build TwiML reply
#     twiml = MessagingResponse()
#     twiml.message(reply_text)
#     return str(twiml)

# if __name__ == "__main__":
#     app.run(port=8000, debug=True)

