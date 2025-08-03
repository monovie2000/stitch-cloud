import os
import requests

IMGBB_API_KEY = os.getenv("IMGBB_API_KEY")

def upload_image(telegram_file_url):
    res = requests.get(telegram_file_url)
    res.raise_for_status()
    encoded_img = res.content

    response = requests.post(
        "https://api.imgbb.com/1/upload",
        params={"key": IMGBB_API_KEY},
        files={"image": encoded_img}
    )
    response.raise_for_status()
    return response.json()["data"]["url"]