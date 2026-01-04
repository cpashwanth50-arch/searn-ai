from flask import Flask, request
import requests, os

app = Flask(__name__)

VERIFY_TOKEN = "searnai_verify"

@app.route("/webhook", methods=["GET", "POST"])
def webhook():

    # 🔹 STEP A: Verification (Meta needs this)
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Forbidden", 403

    # 🔹 STEP B: Message handling
    if request.method == "POST":
        try:
            msg = request.json["entry"][0]["changes"][0]["value"]["messages"][0]
            user_text = msg["text"]["body"]
            user_no = msg["from"]
        except:
            return "ok", 200

        # Ask Gemini
        r = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=" + os.environ["GEMINI_API_KEY"],
            json={"contents":[{"parts":[{"text":user_text}]}]}
        )

        reply = r.json()["candidates"][0]["content"]["parts"][0]["text"]

        # Send WhatsApp reply
        requests.post(
            f"https://graph.facebook.com/v18.0/{os.environ['PHONE_NUMBER_ID']}/messages",
            headers={"Authorization":"Bearer "+os.environ["WHATSAPP_TOKEN"]},
            json={
                "messaging_product": "whatsapp",
                "to": user_no,
                "text": {"body": reply}
            }
        )

        return "ok", 200
