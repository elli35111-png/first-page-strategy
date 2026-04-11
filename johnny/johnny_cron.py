#!/usr/bin/env python3
"""
Johnny Cron Runner — Schedule with cron for automated research cycles
Run via: python johnny_cron.py

Add to crontab for automated execution:
    0 */4 * * * cd ~/first_page_strategy/johnny && python3 johnny_cron.py >> ~/.hermes/cron/johnny.log 2>&1

This sends a Telegram alert with top 3 topics after each run.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from johnny_researcher import run_johnny, DATA_DIR, OUTPUT_FILE, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from datetime import datetime
import json
import urllib.request
import urllib.parse

def send_telegram_summary(report: dict):
    """Send top 3 topics to Telegram after cron run."""
    lines = [
        f"🔍 <b>Johnny Report</b> — {datetime.now().strftime('%H:%M')}",
        ""
    ]

    # Top by views
    lines.append("📊 <b>Top by Views:</b>")
    for i, topic in enumerate(report.get('top_immediate', [])[:3], 1):
        views = f"{topic.get('view_potential', 0):,}"
        lines.append(f"  {i}. {topic.get('title', '')[:45]}")
        lines.append(f"     👁 {views} views | {topic.get('trend_direction', 'stable')}")

    lines.append("")

    # Top by CPM
    lines.append("💰 <b>Top by CPM:</b>")
    for i, topic in enumerate(report.get('top_cpm', [])[:3], 1):
        cpm = topic.get('cpm_estimate', 0)
        lines.append(f"  {i}. {topic.get('title', '')[:40]} — <${cpm}/view")

    if report.get('trending_now'):
        lines.append("")
        lines.append("⚡ <b>Rising Fast:</b>")
        for topic in report['trending_now'][:2]:
            lines.append(f"  • {topic.get('title', '')[:50]}")

    lines.append("")
    lines.append(f"📁 Full: ~/first_page_strategy/johnny_data/latest_topics.json")

    message = "\n".join(lines)
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'HTML'
    })

    try:
        with urllib.request.urlopen(url + '?' + data, timeout=10) as response:
            print("  → Telegram alert sent")
    except Exception as e:
        print(f"  → Telegram alert failed: {e}")

def main():
    print(f"\n{'='*60}")
    print(f"JOHNNY CRON | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    report = run_johnny()

    if report:
        print("\n📱 Sending Telegram summary...")
        send_telegram_summary(report)

        # Count topics by status
        total = report['summary']['total_topics_analyzed']
        categories = report['summary']['categories_covered']

        print(f"\n✅ Cycle complete: {total} topics across {categories} categories")

    return report

if __name__ == "__main__":
    main()