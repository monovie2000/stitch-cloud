from flask import Flask, request
from app.estimate import process_estimation_request
import os

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    return {"status": "Stitch FashionBot Cloud is Running 🧵"}, 200

@app.route(f"/webhook/{os.getenv('TELEGRAM_BOT_TOKEN')}", methods=["POST"])
def telegram_webhook():
    data = request.get_json()

    if "message" in data:
        process_estimation_request(data["message"])

    return {"ok": True}, 200