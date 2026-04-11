"""
Johnny Telegram Alert — Send top topics to Telegram
Add to johnny_cron.py for automated alerts
"""

import os
import urllib.request
import urllib.parse

TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '8634679861:AAFRLqBtixiftTT4uMwU3XJpVqB8SWi8bGE')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID', '8223487960')

def send_telegram(message: str):
    """Send message to Telegram."""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'HTML'
    })
    try:
        with urllib.request.urlopen(url + '?' + data, timeout=10) as response:
            return response.read()
    except Exception as e:
        print(f"Telegram send failed: {e}")
        return None

def alert_top_topics(report: dict):
    """Send top 3 topics to Telegram."""
    lines = ["<b>🔍 Johnny Report</b>\n"]

    lines.append("📊 <b>Top by Views:</b>")
    for i, topic in enumerate(report['top_immediate'][:3], 1):
        lines.append(f"  {i}. {topic['title']}")

    lines.append("\n💰 <b>Top by CPM:</b>")
    for i, topic in enumerate(report['top_cpm'][:3], 1):
        lines.append(f"  {i}. {topic['title']} — ${topic['cpm_estimate']}/view")

    if report.get('quick_wins'):
        lines.append("\n⚡ <b>Quick Wins:</b>")
        for i, topic in enumerate(report['quick_wins'][:3], 1):
            lines.append(f"  {i}. {topic['title']}")

    message = "\n".join(lines)
    send_telegram(message)

if __name__ == "__main__":
    import json
    with open("johnny_data/latest_topics.json") as f:
        report = json.load(f)
    alert_top_topics(report)
    print("Alert sent!")