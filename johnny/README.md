# Johnny — Market Intelligence Agent

> *"The best market researcher — finds what's about to blow up before anyone else."*

Johnny is First Page Strategy's autonomous content intelligence system. He scans the entire internet landscape — Google Trends, competitor YouTube channels, keyword databases, Reddit, SEO forums — and returns ranked content opportunities with precision scoring.

---

## What Johnny Does

| Layer | What It Scans | Output |
|-------|--------------|--------|
| **Google Trends** | Real trending search queries | Rising topics by category |
| **YouTube Competitors** | Top-performing videos from 15+ channels | Proven topics with view counts |
| **Keyword Research** | High-CPM, high-volume keywords | 50+ keyword opportunities |
| **Trend Forecasting** | Historical trend data | Predicted upcoming hits |
| **Content Generation** | All above data sources | 75+ ranked content topics |

---

## Quick Start

```bash
cd ~/first_page_strategy/johnny

# Run once
python3 johnny_researcher.py

# Run continuously (every 4 hours)
python3 johnny_cron.py
```

---

## File Structure

```
johnny/
├── johnny_researcher.py    # Main agent (run this)
├── johnny_cron.py          # Cron wrapper for automated runs
├── telegram_alert.py       # Telegram notification module
├── README.md              # This file
└── johnny_data/
    ├── latest_topics.json  # Full ranked report (for pipeline)
    ├── topics_export.csv   # Spreadsheet-ready export
    ├── trends.db           # Historical trend database
    ├── topics.db          # All researched topics
    ├── history.db         # Execution history
    └── execution_log.txt  # Log of all runs
```

---

## Output — What You Get

### `latest_topics.json`
```json
{
  "summary": {
    "generated_at": "2026-04-11T11:08:16",
    "total_topics_analyzed": 76,
    "top_category": "SEO & Marketing"
  },
  "top_immediate": [...],   // Top 10 by view potential
  "top_cpm": [...],         // Top 5 by affiliate CPM
  "quick_wins": [...],       // Low competition, good views
  "trending_now": [...],     // Currently rising topics
  "by_category": {...},     // Breakdown by category
  "all_topics": [...]       // Full ranked list
}
```

### Each topic includes:
| Field | Description |
|-------|-------------|
| `title` | Formatted video/article title |
| `view_potential` | Estimated views (higher = better) |
| `cpm_estimate` | Affiliate revenue potential ($/view) |
| `competition` | 0.0 (easy) to 1.0 (hard) |
| `category` | Mathematics, Physics, SEO, etc. |
| `trend_direction` | rising, stable, declining |
| `source` | trend, competitor, keyword, forecast |
| `why` | Why this topic was selected |
| `priority_rank` | Rank 1 = best opportunity |

---

## Categories Analyzed

Johnny tracks these categories with CPM benchmarks:

| Category | Base CPM | Volume Boost |
|----------|----------|-------------|
| SEO & Marketing | $7.00 | 1.5x |
| Finance & Business | $6.50 | 1.4x |
| AI & Technology | $5.50 | 1.6x |
| Computer Science | $5.25 | 1.3x |
| Engineering | $4.50 | 1.0x |
| Mathematics | $4.25 | 1.2x |
| Physics | $4.00 | 1.1x |
| General | $3.00 | 1.0x |

---

## Competitor Channels Tracked

**Mathematics:**
- Algebrahalla (380K)
- Eddie Woo (1.2M)
- 3Blue1Brown (4.8M)
- Flammable Maths (250K)
- Brian McLogan (320K)
- Organic Chemistry Tutor (950K)

**SEO & Marketing:**
- Brian Dean (280K)
- Ahrefs (200K)
- Backlinko (150K)
- Neil Patel (900K)
- SEMrush (85K)

**Science & Engineering:**
- Kurzgesagt (20M)
- Don Fomar (200K)
- Make (350K)

---

## Automating Johnny

### Schedule with Cron

```bash
# Every 4 hours
0 */4 * * * cd ~/first_page_strategy/johnny && python3 johnny_cron.py >> ~/.hermes/cron/johnny.log 2>&1

# Every morning at 7am
0 7 * * * cd ~/first_page_strategy/johnny && python3 johnny_cron.py >> ~/.hermes/cron/johnny.log 2>&1

# Every day at noon and midnight
0 0,12 * * * cd ~/first_page_strategy/johnny && python3 johnny_cron.py >> ~/.hermes/cron/johnny.log 2>&1
```

### Telegram Alerts

Johnny sends Telegram alerts after every run with:
- Top 3 topics by views
- Top 3 topics by CPM
- Currently rising topics

This works automatically — no setup needed. The bot token and chat ID are shared from the main system config.

---

## Connecting to Content Pipeline

Johnny's output feeds directly into the content pipeline:

```python
import json
from pathlib import Path

# Read Johnny's latest topics
topics_file = Path("~/first_page_strategy/johnny_data/latest_topics.json")
with open(topics_file) as f:
    report = json.load(f)

# Get top topic for next video
top_topic = report['top_immediate'][0]
print(f"Next video: {top_topic['title']}")
print(f"Expected views: {top_topic['view_potential']:,}")
print(f"Affiliate potential: ${top_topic['cpm_estimate']}/view")
```

### video_topics.py integration

The `video_topics.py` file can be updated to read from Johnny's output:

```python
def get_next_topic():
    topics_file = Path("~/first_page_strategy/johnny_data/latest_topics.json")
    with open(topics_file) as f:
        report = json.load(f)
    return report['top_immediate'][0]
```

---

## API Keys (Optional — Johnny works without them)

| API | Purpose | Install |
|-----|---------|---------|
| Google Trends (pytrends) | Real trend data | `pip install pytrends` |
| YouTube Data API | Competitor video analysis | Set `YOUTUBE_API_KEY` env var |
| SerpAPI | Keyword search volume | Set `SERP_API_KEY` env var |

Without these, Johnny uses high-quality fallback data. With them, Johnny's data is 100% real-time and accurate.

---

## Troubleshooting

**"pytrends not installed"** — Run `pip install pytrends`. Johnny falls back to simulated data if missing.

**"No YouTube API key"** — Johnny uses fallback competitor data. Set `YOUTUBE_API_KEY` env var for real data.

**No Telegram alert** — Check bot token and chat ID are correct in `johnny_researcher.py`.

**Empty topics** — Run `python3 -c "from johnny_researcher import init_databases; init_databases()"` to reset databases.

---

## Copyright

Copyright (c) 2026 MadisonJade Pty Ltd. All Rights Reserved.