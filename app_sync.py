# app_sync.py
import os, logging
from flask import Flask, request, abort
# from twilio.twiml.messaging_response import MessagingResponse
from agents.agents import dummy_agent, web_agent
from shared._helper import send_whatsapp_message, sanitize_response, prepare_content_block

logging.basicConfig(format='[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.route("/chat", methods=["POST"])
def whatsapp_inbound():
    message = request.values.get("Body", "").strip()
    from_no = request.values.get("From", "")  # e.g. 'whatsapp:+12345'
    num_media = int(request.values.get("NumMedia", 0))
    logger.info(f"Received message from {from_no}: {message} | with {num_media} media(s).")

    if num_media:
        send_whatsapp_message(to=from_no, body="I received your media. For now, I only extract your first 3 media. Please wait.")
        return ("", 200)
    if not message and not num_media:
        send_whatsapp_message(to=from_no, body="I didn't receive any text — send me something!")
        return ("", 200)

    question = prepare_content_block(message=message,num_media=num_media,medias=request.values)
    agent = web_agent(from_no)
    try:
        response = agent(question)
        reply_text = sanitize_response(response)
        logger.info(f"Generated reply: {reply_text}")
        send_whatsapp_message(to=from_no, body=reply_text)
    except Exception as e:
        send_whatsapp_message(to=from_no, body="Error generating reply: " + str(e))
    return ("", 200)

if __name__ == "__main__":
    app.run(port=8000, debug=True, threaded=True)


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

