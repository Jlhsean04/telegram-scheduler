import gspread
from google.oauth2.service_account import Credentials
import requests
import os
import schedule
import time
from datetime import datetime
from dotenv import load_dotenv
import traceback

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def connect_sheet():
    creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open(GOOGLE_SHEET_NAME).sheet1
    return sheet

def send_telegram_message(text, image_url=None):
    if image_url and image_url.strip():
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "photo": image_url,
            "caption": text
        }
    else:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": text
        }

    response = requests.post(url, json=payload, timeout=10)
    result = response.json()

    if not result.get("ok"):
        raise Exception(f"Telegram error: {result.get('description', 'Unknown error')}")

    return result

def check_and_post():
    print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Checking...")
    try:
        sheet = connect_sheet()
        rows = sheet.get_all_records()
        now = datetime.now()

        for i, row in enumerate(rows):
            row_number = i + 2

            if row.get("Status") != "Waiting":
                continue

            schedule_time_str = str(row.get("Schedule Time", "")).strip()
            if not schedule_time_str:
                continue

            try:
                schedule_time = datetime.strptime(schedule_time_str, "%Y-%m-%d %H:%M")
            except ValueError:
                sheet.update_cell(row_number, 4, "Failed")
                sheet.update_cell(row_number, 6, "Invalid time format")
                print(f"  ❌ Row {row_number}: Invalid time format")
                continue

            if now >= schedule_time:
                post_text = row.get("Post Text", "")
                image_url = row.get("Image URL", "")

                print(f"  → Sending: {post_text[:40]}...")

                try:
                    send_telegram_message(post_text, image_url)
                    posted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    sheet.update_cell(row_number, 4, "Posted")
                    sheet.update_cell(row_number, 5, posted_at)
                    print(f"  ✅ Success! Posted At: {posted_at}")

                except Exception as e:
                    error_msg = str(e)[:200]
                    sheet.update_cell(row_number, 4, "Failed")
                    sheet.update_cell(row_number, 6, error_msg)
                    print(f"  ❌ Failed: {error_msg}")
            else:
                time_left = schedule_time - now
                minutes_left = int(time_left.total_seconds() / 60)
                print(f"  ⏳ Row {row_number}: {minutes_left} minutes left")

    except Exception as e:
        print(f"  ⚠️ System error: {e}")
        traceback.print_exc()

def main():
    print("🚀 Auto-Poster Started!")
    print("Checking Google Sheet every 5 minutes...\n")
    check_and_post()
    schedule.every(5).minutes.do(check_and_post)
    while True:
        schedule.run_pending()
        time.sleep(30)

if __name__ == "__main__":
    main()