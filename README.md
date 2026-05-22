# Google Sheets → Telegram Auto-Poster

An automation system that reads scheduled posts from a Google Sheet and automatically sends them to Telegram at the specified time.

## ✨ Features
- ✅ Read data from Google Sheets
- ✅ Check schedule every 5 minutes automatically
- ✅ Support sending text + images
- ✅ Auto-update sheet status
- ✅ Complete error handling and logging

## 🛠 Tech Stack
- **Python 3.x**
- **gspread** - Google Sheets API
- **requests** - Telegram API
- **schedule** - Task scheduling
- **python-dotenv** - Environment variable management

---

## 🚀 Setup Instructions

### 1️⃣ Google Cloud Configuration

1. Open [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project: `telegram-poster`
3. Enable these two APIs:
   - Google Sheets API
   - Google Drive API
4. Create a Service Account:
   - **APIs & Services** → **Credentials** → **+ CREATE CREDENTIALS** → **Service Account**
   - Name: `sheets-bot`
   - After creation, click on Service Account → **Keys** → **ADD KEY** → **Create new key** → **JSON**
   - Download `credentials.json` and save it to your project folder
5. Open `credentials.json`, copy the `"client_email"` address
6. Open your Google Sheet → **Share** → Paste the email → Permission: **Editor**

### 2️⃣ Telegram Bot Configuration

1. Open Telegram, search for **@BotFather**
2. Send `/newbot` to create a bot
3. Enter bot name and username (must end with `bot`)
4. BotFather will give you a **Token**, save it
5. Create a Telegram channel/group and add the bot
6. Send a message in the channel/group
7. Open in browser (replace with your token): https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates
8. 8. Find the number after `"chat":{"id":` - this is your **Chat ID**

### 3️⃣ Local Installation

```bash
# Install dependencies
pip install gspread google-auth requests python-dotenv schedule

# Enter project folder
cd telegram-poster

# Create .env file and fill in:
TELEGRAM_BOT_TOKEN=your_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
GOOGLE_SHEET_NAME=your_google_sheet_name

# Run the program
python main.py
```

---

## 📋 Google Sheet Format

Your Google Sheet needs these 6 columns:

| Post Text | Image URL | Schedule Time | Status | Posted At | Error |
|-----------|-----------|---------------|--------|-----------|-------|
| Your message text | https://example.com/image.jpg | 2026-05-22 12:00 | Waiting | | |

**Column Description:**
- **Post Text** - The message content to send
- **Image URL** - Image link (optional, leave empty for text-only)
- **Schedule Time** - Send time (format: YYYY-MM-DD HH:MM)
- **Status** - Status (Waiting / Posted / Failed) - Start with `Waiting`
- **Posted At** - Actual send time (auto-filled by program)
- **Error** - Error message (auto-filled by program)

---

## ⚙️ How It Works
1. Program runs every 5 minutes after startup
2. Read all rows from Google Sheet
3. Check rows with Status = "Waiting" and Schedule Time reached
4. Call Telegram API to send message + image
5. Success → Status = "Posted", fill in Posted At timestamp
6. Failure → Status = "Failed", record error message
7. Loop and repeat

---

## 🔧 Error Handling

The system automatically catches and handles these errors:

| Error Type | Handling |
|------------|----------|
| Invalid time format | Status = Failed, record error message |
| Telegram API failure | Status = Failed, save API error response |
| Network timeout | Catch exception, log error |
| Google Sheet connection failure | Print error, continue checking |

---

## 📺 Demo

System tested successfully with 3 sample posts, all sent to Telegram:

✅ Good morning (with forest image)  
✅ Good Afternoon (with animal image)  
✅ Good Night (with nature image)  

All messages automatically recorded as "Posted" in Google Sheet with timestamps.

---

## 📁 Project Structure
telegram-poster/
├── main.py                 # Main program
├── credentials.json        # Google Service Account (don't upload publicly!)
├── .env                    # Configuration file (don't upload!)
├── .gitignore             # Git ignore file
└── README.md              # Documentation

## 🎁 Bonus Features

### 📊 Dashboard
A web-based dashboard to monitor all posts in real-time.

**Run the dashboard:**
```bash
python dashboard.py
```
Then open: `http://localhost:5000`

**Dashboard features:**
- View all posts with status (Posted / Waiting / Failed)
- Real-time statistics (Total / Posted / Waiting / Failed)
- Manual "Post Now" button for each Waiting post
- Refresh button to reload data

### 🖼️ Image Support
The system supports sending both text and images to Telegram.
Simply add an image URL in the Image URL column of the sheet.
