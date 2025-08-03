import os
import requests
import gspread
from oauth2client.service_account import ServiceAccountCredentials

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME")
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH")

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    }
    requests.post(url, json=payload)

def extract_text_and_image(message):
    chat_id = message["chat"]["id"]
    text = message.get("text")
    photo = message.get("photo")

    image_url = None
    if photo:
        file_id = photo[-1]["file_id"]
        file_path_res = requests.get(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getFile?file_id={file_id}")
        file_path = file_path_res.json()["result"]["file_path"]
        image_url = f"https://api.telegram.org/file/bot{TELEGRAM_TOKEN}/{file_path}"

    return chat_id, text, image_url

def save_to_sheets(data):
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_CREDENTIALS_PATH, scope)
    client = gspread.authorize(creds)

    sheet = client.open(SHEET_NAME).sheet1
    sheet.append_row([data["Request Label"], data["Description Prompt"], data["Date of Estimate"], data["Breakdown"]])

def ask_followup_questions(prompt):
    # Simple logic for now
    questions = []
    if "fabric" not in prompt.lower():
        questions.append("🧵 What type of fabric are you considering for this design?")
    if "size" not in prompt.lower():
        questions.append("📏 What size or measurement range is the design intended for?")
    if "style" not in prompt.lower():
        questions.append("👗 Could you briefly describe the style or silhouette?")
    return questions