from flask import Flask, render_template_string, request, redirect, url_for
import gspread
from google.oauth2.service_account import Credentials
import requests
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

app = Flask(__name__)

def connect_sheet():
    creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open(GOOGLE_SHEET_NAME).sheet1
    return sheet

def send_telegram_message(text, image_url=None):
    if image_url and image_url.strip():
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
        payload = {"chat_id": TELEGRAM_CHAT_ID, "photo": image_url, "caption": text}
    else:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text}

    response = requests.post(url, json=payload, timeout=10)
    result = response.json()
    if not result.get("ok"):
        raise Exception(f"Telegram error: {result.get('description', 'Unknown error')}")
    return result

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Telegram Auto-Poster Dashboard</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f0f2f5; }

        .header {
            background: #0088cc;
            color: white;
            padding: 20px 30px;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .header h1 { font-size: 22px; }
        .header span { font-size: 28px; }

        .container { padding: 30px; max-width: 1200px; margin: 0 auto; }

        .stats {
            display: flex;
            gap: 20px;
            margin-bottom: 30px;
            flex-wrap: wrap;
        }
        .stat-card {
            background: white;
            padding: 20px 30px;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            text-align: center;
            flex: 1;
            min-width: 140px;
        }
        .stat-card .number { font-size: 36px; font-weight: bold; }
        .stat-card .label { color: #888; margin-top: 5px; font-size: 14px; }
        .stat-card.total .number { color: #0088cc; }
        .stat-card.posted .number { color: #28a745; }
        .stat-card.waiting .number { color: #ffc107; }
        .stat-card.failed .number { color: #dc3545; }

        .card {
            background: white;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .card-header {
            padding: 16px 24px;
            border-bottom: 1px solid #eee;
            font-weight: bold;
            font-size: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .refresh-btn {
            background: #0088cc;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 13px;
            text-decoration: none;
        }
        .refresh-btn:hover { background: #006fa8; }

        table { width: 100%; border-collapse: collapse; }
        th {
            background: #f8f9fa;
            padding: 12px 16px;
            text-align: left;
            font-size: 13px;
            color: #666;
            border-bottom: 1px solid #eee;
        }
        td {
            padding: 14px 16px;
            border-bottom: 1px solid #f5f5f5;
            font-size: 14px;
            vertical-align: middle;
        }
        tr:last-child td { border-bottom: none; }
        tr:hover td { background: #fafafa; }

        .status-badge {
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
        }
        .status-posted { background: #d4edda; color: #155724; }
        .status-waiting { background: #fff3cd; color: #856404; }
        .status-failed { background: #f8d7da; color: #721c24; }

        .post-now-btn {
            background: #28a745;
            color: white;
            border: none;
            padding: 6px 14px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 12px;
        }
        .post-now-btn:hover { background: #218838; }
        .post-now-btn:disabled {
            background: #ccc;
            cursor: not-allowed;
        }

        .text-truncate {
            max-width: 200px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .alert {
            padding: 12px 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-size: 14px;
        }
        .alert-success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .alert-error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }

        .empty { text-align: center; padding: 40px; color: #999; }
    </style>
</head>
<body>

<div class="header">
    <span>📬</span>
    <h1>Telegram Auto-Poster Dashboard</h1>
</div>

<div class="container">

    {% if message %}
    <div class="alert alert-{{ message_type }}">{{ message }}</div>
    {% endif %}

    <!-- Stats -->
    <div class="stats">
        <div class="stat-card total">
            <div class="number">{{ total }}</div>
            <div class="label">Total Posts</div>
        </div>
        <div class="stat-card posted">
            <div class="number">{{ posted }}</div>
            <div class="label">Posted</div>
        </div>
        <div class="stat-card waiting">
            <div class="number">{{ waiting }}</div>
            <div class="label">Waiting</div>
        </div>
        <div class="stat-card failed">
            <div class="number">{{ failed }}</div>
            <div class="label">Failed</div>
        </div>
    </div>

    <!-- Table -->
    <div class="card">
        <div class="card-header">
            📋 All Posts
            <a href="/" class="refresh-btn">🔄 Refresh</a>
        </div>

        {% if rows %}
        <table>
            <thead>
                <tr>
                    <th>#</th>
                    <th>Post Text</th>
                    <th>Schedule Time</th>
                    <th>Status</th>
                    <th>Posted At</th>
                    <th>Error</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                {% for row in rows %}
                <tr>
                    <td>{{ loop.index }}</td>
                    <td><div class="text-truncate" title="{{ row['Post Text'] }}">{{ row['Post Text'] }}</div></td>
                    <td>{{ row['Schedule Time'] }}</td>
                    <td>
                        {% if row['Status'] == 'Posted' %}
                            <span class="status-badge status-posted">✅ Posted</span>
                        {% elif row['Status'] == 'Waiting' %}
                            <span class="status-badge status-waiting">⏳ Waiting</span>
                        {% elif row['Status'] == 'Failed' %}
                            <span class="status-badge status-failed">❌ Failed</span>
                        {% else %}
                            <span class="status-badge">{{ row['Status'] }}</span>
                        {% endif %}
                    </td>
                    <td>{{ row['Posted At'] or '-' }}</td>
                    <td style="color: #dc3545; font-size: 12px; max-width: 150px;">
                        {{ row['Error'][:50] + '...' if row['Error'] and row['Error']|length > 50 else row['Error'] or '-' }}
                    </td>
                    <td>
                        {% if row['Status'] == 'Waiting' or row['Status'] == 'Failed' %}
                        <form method="POST" action="/post_now" style="display:inline;">
                            <input type="hidden" name="row_index" value="{{ loop.index }}">
                            <button type="submit" class="post-now-btn">🚀 Post Now</button>
                        </form>
                        {% else %}
                            <button class="post-now-btn" disabled>-</button>
                        {% endif %}
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% else %}
        <div class="empty">No posts found in Google Sheet.</div>
        {% endif %}
    </div>

</div>
</body>
</html>
"""

@app.route("/")
def index():
    message = request.args.get("message", "")
    message_type = request.args.get("type", "success")

    try:
        sheet = connect_sheet()
        rows = sheet.get_all_records()
    except Exception as e:
        rows = []
        message = f"Error loading sheet: {e}"
        message_type = "error"

    total = len(rows)
    posted = sum(1 for r in rows if r.get("Status") == "Posted")
    waiting = sum(1 for r in rows if r.get("Status") == "Waiting")
    failed = sum(1 for r in rows if r.get("Status") == "Failed")

    return render_template_string(
        HTML_TEMPLATE,
        rows=rows,
        total=total,
        posted=posted,
        waiting=waiting,
        failed=failed,
        message=message,
        message_type=message_type
    )

@app.route("/post_now", methods=["POST"])
def post_now():
    row_index = int(request.form.get("row_index"))
    row_number = row_index + 1  # +1 because header row

    try:
        sheet = connect_sheet()
        rows = sheet.get_all_records()
        row = rows[row_index - 1]

        post_text = row.get("Post Text", "")
        image_url = row.get("Image URL", "")

        send_telegram_message(post_text, image_url)

        posted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sheet.update_cell(row_number, 4, "Posted")
        sheet.update_cell(row_number, 5, posted_at)
        sheet.update_cell(row_number, 6, "")

        return redirect(url_for("index", message=f"✅ Post '{post_text[:30]}...' sent successfully!", type="success"))

    except Exception as e:
        try:
            sheet = connect_sheet()
            sheet.update_cell(row_number, 4, "Failed")
            sheet.update_cell(row_number, 6, str(e)[:200])
        except:
            pass
        return redirect(url_for("index", message=f"❌ Failed to send: {e}", type="error"))

if __name__ == "__main__":
    print("🌐 Dashboard running at: http://localhost:5000")
    app.run(debug=False, port=5000)