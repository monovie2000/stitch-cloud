import os
import requests
from app.imgbb import upload_image
from app.utils import extract_text_and_image, send_message, save_to_sheets, ask_followup_questions
import datetime

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

def call_deepseek(prompt, image_url=None):
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    body = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "system",
                "content": "You are Stitch, a fashion AI that estimates fabric, material, labor costs, market price range, and profits for Ready-to-Wear and Made-to-Order designs. Always ask follow-up questions if details are missing."
            },
            {
                "role": "user",
                "content": f"{prompt} {'Image: ' + image_url if image_url else ''}"
            }
        ]
    }

    res = requests.post("https://api.deepseek.com/v1/chat/completions", json=body, headers=headers)
    res.raise_for_status()
    return res.json()["choices"][0]["message"]["content"]

def process_estimation_request(message):
    chat_id, text, image_url = extract_text_and_image(message)

    if not text:
        send_message(chat_id, "Please send a description or image of the outfit.")
        return

    # Upload photo to ImgBB if needed
    if image_url:
        image_url = upload_image(image_url)

    # Call DeepSeek for full estimate
    try:
        estimate = call_deepseek(text, image_url)
    except Exception as e:
        send_message(chat_id, f"⚠️ Estimation failed: {e}")
        return

    # Save result
    save_to_sheets({
        "Request Label": text[:40],
        "Description Prompt": text,
        "Date of Estimate": datetime.datetime.utcnow().isoformat(),
        "Breakdown": estimate
    })

    # Reply with estimate
    send_message(chat_id, estimate)

    # Ask follow-up questions
    followups = ask_followup_questions(text)
    for q in followups:
        send_message(chat_id, q)