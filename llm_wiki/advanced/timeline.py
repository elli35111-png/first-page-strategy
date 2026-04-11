"""
LLM Wiki - Timeline Module
Visual timeline of wiki growth and content evolution.
Tracks entry creation, edits, category growth, and link development over time.
"""

import os
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

# Configuration
WIKI_DIR = Path(os.path.expanduser('~/first_page_strategy/llm_wiki'))
CACHE_DIR = WIKI_DIR / 'cache'


class WikiTimeline:
    """Visual timeline tracking wiki growth and evolution."""
    
    def __init__(self):
        self.cache_dir = Path(CACHE_DIR)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.timeline_file = self.cache_dir / 'wiki_timeline.json'
        self.growth_file = self.cache_dir / 'growth_metrics.json'
        
        self.timeline = self._load_timeline()
    
    def _load_timeline(self):
        """Load existing timeline data."""
        if self.timeline_file.exists():
            try:
                return json.loads(self.timeline_file.read_text())
            except:
                pass
        return {'entries': [], 'milestones': [], 'last_updated': None}
    
    def _save_timeline(self):
        """Save timeline data."""
        self.timeline_file.write_text(json.dumps(self.timeline, indent=2))
    
    def scan_wiki_directory(self):
        """Scan wiki directory and collect file metadata."""
        wiki_dir = WIKI_DIR / 'wiki'
        if not wiki_dir.exists():
            return []
        
        entries = []
        for md_file in wiki_dir.glob('*.md'):
            stat = md_file.stat()
            content = md_file.read_text()
            
            # Extract title
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            title = title_match.group(1).strip() if title_match else md_file.stem
            
            # Count content metrics
            word_count = len(content.split())
            line_count = len(content.split('\n'))
            heading_count = len(re.findall(r'^#+\s+', content, re.MULTILINE))
            link_count = len(re.findall(r'\[\[|\]\(', content))
            
            # Extract categories
            categories = []
            metadata_file = md_file.with_suffix('.meta.json')
            if metadata_file.exists():
                try:
                    metadata = json.loads(metadata_file.read_text())
                    categories = metadata.get('categories', [])
                except:
                    pass
            
            entries.append({
                'title': title,
                'filename': md_file.name,
                'path': str(md_file.relative_to(WIKI_DIR)),
                'size_bytes': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'word_count': word_count,
                'line_count': line_count,
                'heading_count': heading_count,
                'link_count': link_count,
                'categories': categories
            })
        
        return entries
    
    def build_timeline(self):
        """Build complete timeline from current wiki state."""
        entries = self.scan_wiki_directory()
        
        # Convert to timeline events
        events = []
        for entry in entries:
            # Creation event
            events.append({
                'date': entry['created'][:10],
                'type': 'created',
                'title': entry['title'],
                'details': {
                    'filename': entry['filename'],
                    'word_count': entry['word_count']
                }
            })
            
            # Modification event (if significantly different from creation)
            if entry['modified'][:10] != entry['created'][:10]:
                events.append({
                    'date': entry['modified'][:10],
                    'type': 'modified',
                    'title': entry['title'],
                    'details': {
                        'word_count': entry['word_count'],
                        'categories': entry['categories']
                    }
                })
        
        # Sort events by date
        events.sort(key=lambda x: x['date'])
        
        self.timeline['entries'] = events
        self.timeline['last_updated'] = datetime.now().isoformat()
        self._save_timeline()
        
        return self.timeline
    
    def calculate_growth_metrics(self):
        """Calculate growth metrics over time."""
        entries = self.scan_wiki_directory()
        
        # Group by creation date
        by_date = defaultdict(list)
        for entry in entries:
            date = entry['created'][:10]
            by_date[date].append(entry)
        
        # Calculate cumulative totals
        dates_sorted = sorted(by_date.keys())
        cumulative = []
        total_words = 0
        total_entries = 0
        total_links = 0
        
        for date in dates_sorted:
            day_entries = by_date[date]
            day_words = sum(e['word_count'] for e in day_entries)
            day_links = sum(e['link_count'] for e in day_entries)
            
            total_entries += len(day_entries)
            total_words += day_words
            total_links += day_links
            
            cumulative.append({
                'date': date,
                'new_entries': len(day_entries),
                'cumulative_entries': total_entries,
                'cumulative_words': total_words,
                'cumulative_links': total_links,
                'avg_words_per_entry': total_words // total_entries if total_entries > 0 else 0
            })
        
        return {
            'daily': cumulative,
            'summary': {
                'total_entries': total_entries,
                'total_words': total_words,
                'total_links': total_links,
                'first_entry_date': dates_sorted[0] if dates_sorted else None,
                'last_entry_date': dates_sorted[-1] if dates_sorted else None,
                'date_range_days': (datetime.fromisoformat(dates_sorted[-1]) - datetime.fromisoformat(dates_sorted[0])).days 
                                   if len(dates_sorted) > 1 else 0
            }
        }
    
    def detect_milestones(self):
        """Detect significant milestones in wiki growth."""
        metrics = self.calculate_growth_metrics()
        milestones = []
        
        prev_entries = 0
        for day in metrics['daily']:
            entries = day['cumulative_entries']
            
            # Milestone: every 10 entries
            if entries > 0 and entries % 10 == 0 and prev_entries % 10 != 0:
                milestones.append({
                    'date': day['date'],
                    'type': 'entries_milestone',
                    'title': f'{entries} Entries',
                    'description': f'Wiki reached {entries} total entries'
                })
            
            # Milestone: first entry
            if entries == 1 and prev_entries == 0:
                milestones.append({
                    'date': day['date'],
                    'type': 'first_entry',
                    'title': 'First Entry',
                    'description': 'Wiki created with first entry'
                })
            
            prev_entries = entries
        
        # Add word count milestones
        prev_words = 0
        for day in metrics['daily']:
            words = day['cumulative_words']
            
            if words >= 1000 and prev_words < 1000:
                milestones.append({
                    'date': day['date'],
                    'type': 'word_milestone',
                    'title': '1,000 Words',
                    'description': 'Wiki content reached 1,000 words'
                })
            
            if words >= 10000 and prev_words < 10000:
                milestones.append({
                    'date': day['date'],
                    'type': 'word_milestone',
                    'title': '10,000 Words',
                    'description': 'Wiki content reached 10,000 words'
                })
            
            prev_words = words
        
        # Sort milestones by date
        milestones.sort(key=lambda x: x['date'])
        self.timeline['milestones'] = milestones
        self._save_timeline()
        
        return milestones
    
    def render_text_timeline(self, months_back=3):
        """Render timeline as ASCII text."""
        metrics = self.calculate_growth_metrics()
        
        if not metrics['daily']:
            return "No timeline data available. Run --scan first."
        
        # Filter to specified months
        cutoff = (datetime.now() - timedelta(days=months_back * 30)).strftime('%Y-%m-%d')
        filtered = [d for d in metrics['daily'] if d['date'] >= cutoff]
        
        if not filtered:
            cutoff = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
            filtered = [d for d in metrics['daily'] if d['date'] >= cutoff]
        
        lines = []
        lines.append("=" * 60)
        lines.append("WIKI GROWTH TIMELINE")
        lines.append("=" * 60)
        lines.append("")
        
        # Summary stats
        summary = metrics['summary']
        lines.append(f"Total Entries: {summary['total_entries']}")
        lines.append(f"Total Words: {summary['total_words']:,}")
        lines.append(f"Total Links: {summary['total_links']}")
        if summary['date_range_days']:
            lines.append(f"Growth Period: {summary['date_range_days']} days")
        lines.append("")
        
        # Timeline visualization
        lines.append("Timeline (entries per day):")
        lines.append("-" * 60)
        
        for day in filtered[-20:]:  # Last 20 data points
            date = day['date']
            new = day['new_entries']
            cumulative = day['cumulative_entries']
            
            bar = '█' * new if new > 0 else '·'
            lines.append(f"{date} |{bar:20}| +{new:2} ({cumulative:3} total)")
        
        lines.append("")
        
        # Milestones
        if self.timeline['milestones']:
            lines.append("Milestones:")
            lines.append("-" * 60)
            for m in self.timeline['milestones'][-10:]:
                lines.append(f"  [{m['date']}] {m['title']} - {m['description']}")
        
        return '\n'.join(lines)
    
    def render_html_timeline(self, output_file=None):
        """Render timeline as interactive HTML."""
        metrics = self.calculate_growth_metrics()
        milestones = self.timeline.get('milestones', [])
        
        # Prepare chart data
        chart_dates = [d['date'] for d in metrics['daily']][-30:]
        chart_entries = [d['cumulative_entries'] for d in metrics['daily']][-30:]
        chart_words = [d['cumulative_words'] for d in metrics['daily']][-30:]
        
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Wiki Growth Timeline - First Page Strategy</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
               max-width: 1200px; margin: 0 auto; padding: 20px; background: #f8f9fa; }
        h1 { color: #2c3e50; text-align: center; }
        .summary { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; 
                   margin: 20px 0; }
        .stat-card { background: white; padding: 20px; border-radius: 10px; 
                     box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center; }
        .stat-number { font-size: 2.5em; font-weight: bold; color: #3498db; }
        .stat-label { color: #7f8c8d; margin-top: 5px; }
        .chart-container { background: white; padding: 20px; border-radius: 10px; 
                          box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin: 20px 0; }
        .milestones { background: white; padding: 20px; border-radius: 10px; 
                      box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin: 20px 0; }
        .milestone { padding: 10px; border-left: 4px solid #3498db; margin: 10px 0; }
        .milestone-date { color: #7f8c8d; font-size: 0.9em; }
        .milestone-title { font-weight: bold; color: #2c3e50; }
        .timeline-list { max-height: 400px; overflow-y: auto; }
        @media (max-width: 768px) {
            .summary { grid-template-columns: repeat(2, 1fr); }
        }
    </style>
</head>
<body>
    <h1>📈 Wiki Growth Timeline</h1>
    
    <div class="summary">
        <div class="stat-card">
            <div class="stat-number">""" + str(metrics['summary']['total_entries']) + """</div>
            <div class="stat-label">Total Entries</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">""" + f"{metrics['summary']['total_words']:,}" + """</div>
            <div class="stat-label">Total Words</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">""" + str(metrics['summary']['total_links']) + """</div>
            <div class="stat-label">Total Links</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">""" + str(metrics['summary']['date_range_days']) + """</div>
            <div class="stat-label">Days Active</div>
        </div>
    </div>
    
    <div class="chart-container">
        <h2>Growth Over Time</h2>
        <canvas id="growthChart" height="100"></canvas>
    </div>
    
    <div class="chart-container">
        <h2>Content Volume</h2>
        <canvas id="wordsChart" height="100"></canvas>
    </div>
    
    <div class="milestones">
        <h2>Milestones</h2>
        <div class="timeline-list">
"""
        
        for m in reversed(milestones[-15:]):
            html += f"""
            <div class="milestone">
                <div class="milestone-date">{m['date']}</div>
                <div class="milestone-title">{m['title']}</div>
                <div>{m['description']}</div>
            </div>
"""
        
        html += """
        </div>
    </div>
    
    <script>
        const dates = """ + json.dumps(chart_dates) + """;
        const entries = """ + json.dumps(chart_entries) + """;
        const words = """ + json.dumps(chart_words) + """;
        
        new Chart(document.getElementById('growthChart'), {
            type: 'line',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Cumulative Entries',
                    data: entries,
                    borderColor: '#3498db',
                    backgroundColor: 'rgba(52, 152, 219, 0.1)',
                    fill: true,
                    tension: 0.3
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { position: 'top' } },
                scales: { y: { beginAtZero: true } }
            }
        });
        
        new Chart(document.getElementById('wordsChart'), {
            type: 'bar',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Total Words',
                    data: words.map(w => w / 1000),
                    backgroundColor: '#2ecc71'
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { position: 'top' } },
                scales: { y: { beginAtZero: true, title: { display: true, text: 'Words (thousands)' } } }
            }
        });
    </script>
</body>
</html>"""
        
        if output_file:
            Path(output_file).write_text(html)
        
        return html
    
    def render_markdown_timeline(self):
        """Render timeline as markdown for wiki inclusion."""
        metrics = self.calculate_growth_metrics()
        milestones = self.timeline.get('milestones', [])
        
        md = """# Wiki Growth Timeline

## Overview

| Metric | Value |
|--------|-------|
| Total Entries | {total_entries} |
| Total Words | {total_words:,} |
| Total Links | {total_links} |
| Date Range | {start_date} to {end_date} |

## Growth Chart

<!-- Chart data: last 30 days -->

```
Entries over time:
{daily_chart}
```

## Recent Activity

| Date | New Entries | Cumulative | Words Added |
|------|-------------|------------|-------------|
""".format(
            total_entries=metrics['summary']['total_entries'],
            total_words=metrics['summary']['total_words'],
            total_links=metrics['summary']['total_links'],
            start_date=metrics['summary']['first_entry_date'] or 'N/A',
            end_date=metrics['summary']['last_entry_date'] or 'N/A',
            daily_chart='\n'.join([f"| {d['date']} | +{d['new_entries']} | {d['cumulative_entries']} |" 
                                  for d in metrics['daily'][-14:]])
        )
        
        # Add recent entries
        recent = sorted(self.scan_wiki_directory(), 
                       key=lambda x: x['created'], 
                       reverse=True)[:10]
        
        md += "\n## Recent Entries\n\n"
        for entry in recent:
            md += f"- [[{entry['title']}]] - {entry['created'][:10]} ({entry['word_count']} words)\n"
        
        # Add milestones
        if milestones:
            md += "\n## Milestones\n\n"
            for m in milestones[-10:]:
                md += f"- **{m['date']}**: {m['title']} - {m['description']}\n"
        
        return md
    
    def export_json_timeline(self, output_file=None):
        """Export timeline data as JSON."""
        self.build_timeline()
        self.detect_milestones()
        metrics = self.calculate_growth_metrics()
        
        data = {
            'timeline': self.timeline,
            'growth_metrics': metrics,
            'exported_at': datetime.now().isoformat()
        }
        
        if output_file:
            Path(output_file).write_text(json.dumps(data, indent=2))
        
        return data
    
    def get_growth_streak(self):
        """Calculate current growth streak (consecutive days with activity)."""
        metrics = self.calculate_growth_metrics()
        if not metrics['daily']:
            return 0
        
        dates = [d['date'] for d in metrics['daily']]
        dates.sort(reverse=True)
        
        streak = 0
        expected = datetime.now().date()
        
        for date_str in dates:
            date = datetime.fromisoformat(date_str).date()
            diff = (expected - date).days
            
            if diff <= 1:
                streak += 1
                expected = date
            else:
                break
        
        return streak


def main():
    """CLI interface for timeline operations."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Wiki timeline and growth tracking')
    parser.add_argument('--scan', action='store_true', help='Scan wiki and build timeline')
    parser.add_argument('--display', action='store_true', help='Display text timeline')
    parser.add_argument('--export-html', type=str, help='Export timeline as HTML')
    parser.add_argument('--export-json', type=str, help='Export timeline as JSON')
    parser.add_argument('--export-md', action='store_true', help='Export timeline as Markdown')
    parser.add_argument('--milestones', action='store_true', help='Show detected milestones')
    parser.add_argument('--streak', action='store_true', help='Show current growth streak')
    parser.add_argument('--months', type=int, default=3, help='Months of history to show')
    
    args = parser.parse_args()
    
    timeline = WikiTimeline()
    
    if args.scan:
        print("Scanning wiki and building timeline...")
        timeline.build_timeline()
        timeline.detect_milestones()
        print("Timeline built successfully")
        print(f"Milestones detected: {len(timeline.timeline.get('milestones', []))}")
    
    elif args.display:
        print(timeline.render_text_timeline(months_back=args.months))
    
    elif args.export_html:
        html = timeline.render_html_timeline(args.export_html)
        print(f"HTML timeline exported to {args.export_html}")
    
    elif args.export_json:
        timeline.export_json_timeline(args.export_json)
        print(f"JSON timeline exported to {args.export_json}")
    
    elif args.export_md:
        print(timeline.render_markdown_timeline())
    
    elif args.milestones:
        timeline.build_timeline()
        milestones = timeline.detect_milestones()
        if milestones:
            print("Detected Milestones:")
            for m in milestones:
                print(f"  [{m['date']}] {m['title']}: {m['description']}")
        else:
            print("No milestones detected yet")
    
    elif args.streak:
        streak = timeline.get_growth_streak()
        print(f"Current growth streak: {streak} consecutive days")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
