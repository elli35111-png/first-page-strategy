"""
LLM Wiki - Weekly Digest Module
Auto-generates weekly summaries of new wiki entries and updates.
Tracks wiki growth and provides newsletter-style digests.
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
DIGESTS_DIR = WIKI_DIR / 'digests'


class WeeklyDigest:
    """Generate weekly digest summaries of wiki activity."""
    
    def __init__(self):
        self.cache_dir = Path(CACHE_DIR)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.digests_dir = Path(DIGESTS_DIR)
        self.digests_dir.mkdir(parents=True, exist_ok=True)
        
        self.digest_index_file = self.cache_dir / 'digest_index.json'
        self.activity_file = self.cache_dir / 'wiki_activity.json'
    
    def get_all_entries(self):
        """Get all wiki entries with their metadata."""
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
            
            # Extract categories
            categories = []
            metadata_file = md_file.with_suffix('.meta.json')
            if metadata_file.exists():
                try:
                    metadata = json.loads(metadata_file.read_text())
                    categories = metadata.get('categories', [])
                except:
                    pass
            
            # Count words and links
            word_count = len(content.split())
            link_count = len(re.findall(r'\[\[|\]\(http', content))
            
            entries.append({
                'title': title,
                'path': str(md_file.relative_to(WIKI_DIR)),
                'file': md_file.name,
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'categories': categories,
                'word_count': word_count,
                'link_count': link_count
            })
        
        return entries
    
    def get_entries_for_period(self, start_date, end_date):
        """Get entries created or modified within a date range."""
        entries = self.get_all_entries()
        period_entries = []
        
        start = datetime.fromisoformat(start_date) if isinstance(start_date, str) else start_date
        end = datetime.fromisoformat(end_date) if isinstance(end_date, str) else end_date
        
        for entry in entries:
            modified = datetime.fromisoformat(entry['modified'])
            if start <= modified <= end:
                period_entries.append(entry)
        
        return period_entries
    
    def calculate_date_range(self, reference_date=None, weeks_back=1):
        """Calculate start and end dates for weekly digest."""
        if reference_date is None:
            reference_date = datetime.now()
        
        # End date is the reference date
        end_date = reference_date
        
        # Start date is weeks_back weeks ago
        start_date = end_date - timedelta(weeks=weeks_back)
        
        return start_date, end_date
    
    def generate_digest_content(self, start_date, end_date):
        """Generate digest content for the specified period."""
        entries = self.get_entries_for_period(start_date, end_date)
        
        # Group by category
        by_category = defaultdict(list)
        for entry in entries:
            for cat in entry['categories']:
                by_category[cat].append(entry)
            
            if not entry['categories']:
                by_category['uncategorized'].append(entry)
        
        # Calculate stats
        total_words = sum(e['word_count'] for e in entries)
        total_links = sum(e['link_count'] for e in entries)
        
        digest = {
            'period': {
                'start': start_date.isoformat() if isinstance(start_date, datetime) else start_date,
                'end': end_date.isoformat() if isinstance(end_date, datetime) else end_date
            },
            'summary': {
                'total_entries': len(entries),
                'total_words': total_words,
                'total_links': total_links,
                'categories_updated': len(by_category)
            },
            'by_category': dict(by_category),
            'entries': entries,
            'generated_at': datetime.now().isoformat()
        }
        
        return digest
    
    def format_markdown_digest(self, digest):
        """Format digest as markdown for wiki display."""
        start = digest['period']['start'][:10]
        end = digest['period']['end'][:10]
        
        md = f"""# Weekly Wiki Digest
## {start} to {end}

**Generated:** {digest['generated_at'][:10]}

## Summary

- **New/Updated Entries:** {digest['summary']['total_entries']}
- **Words Added:** {digest['summary']['total_words']:,}
- **Links Created:** {digest['summary']['total_links']}
- **Categories Updated:** {digest['summary']['categories_updated']}

"""
        
        if digest['by_category']:
            md += "## By Category\n\n"
            
            for category, entries in sorted(digest['by_category'].items()):
                if category == 'uncategorized':
                    continue
                
                md += f"### {category.replace('_', ' ').title()}\n\n"
                for entry in entries:
                    md += f"- [[{entry['title']}]] ({entry['word_count']} words)\n"
                md += "\n"
        
        # Add uncategorized entries
        if 'uncategorized' in digest['by_category']:
            md += "### Uncategorized\n\n"
            for entry in digest['by_category']['uncategorized']:
                md += f"- [[{entry['title']}]] ({entry['word_count']} words)\n"
            md += "\n"
        
        # Top entries by word count
        if digest['entries']:
            md += "## Largest Contributions\n\n"
            top_entries = sorted(digest['entries'], key=lambda x: x['word_count'], reverse=True)[:5]
            for entry in top_entries:
                md += f"- **{entry['title']}** - {entry['word_count']:,} words\n"
        
        return md
    
    def format_html_digest(self, digest):
        """Format digest as HTML email."""
        start = digest['period']['start'][:10]
        end = digest['period']['end'][:10]
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
               max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                   color: white; padding: 30px; border-radius: 10px; text-align: center; }}
        .summary {{ display: flex; justify-content: space-around; margin: 20px 0; }}
        .stat {{ text-align: center; }}
        .stat-number {{ font-size: 2em; font-weight: bold; color: #667eea; }}
        .stat-label {{ color: #666; }}
        .category {{ margin: 20px 0; }}
        .category-header {{ background: #f5f5f5; padding: 10px 15px; 
                            border-radius: 5px; font-weight: bold; }}
        .entry {{ padding: 8px 0; border-bottom: 1px solid #eee; }}
        .entry a {{ color: #333; text-decoration: none; }}
        .entry a:hover {{ color: #667eea; }}
        .footer {{ text-align: center; color: #999; margin-top: 30px; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📚 Weekly Wiki Digest</h1>
        <p>{start} to {end}</p>
    </div>
    
    <div class="summary">
        <div class="stat">
            <div class="stat-number">{digest['summary']['total_entries']}</div>
            <div class="stat-label">Entries</div>
        </div>
        <div class="stat">
            <div class="stat-number">{digest['summary']['total_words']:,}</div>
            <div class="stat-label">Words</div>
        </div>
        <div class="stat">
            <div class="stat-number">{digest['summary']['total_links']}</div>
            <div class="stat-label">Links</div>
        </div>
    </div>
"""
        
        if digest['by_category']:
            for category, entries in sorted(digest['by_category'].items()):
                if category == 'uncategorized':
                    continue
                html += f"""
    <div class="category">
        <div class="category-header">{category.replace('_', ' ').title()}</div>
"""
                for entry in entries:
                    html += f"""
        <div class="entry">📄 <a href="{entry['path']}">{entry['title']}</a> ({entry['word_count']} words)</div>
"""
                html += """
    </div>
"""
        
        html += f"""
    <div class="footer">
        Generated by LLM Wiki Weekly Digest
    </div>
</body>
</html>"""
        
        return html
    
    def save_digest(self, digest, filename=None):
        """Save digest to file and update index."""
        if filename is None:
            start = digest['period']['start'][:10]
            end = digest['period']['end'][:10]
            filename = f"digest_{start}_to_{end}.md"
        
        digest_path = self.digests_dir / filename
        content = self.format_markdown_digest(digest)
        digest_path.write_text(content)
        
        # Also save JSON version
        json_path = digest_path.with_suffix('.json')
        json_path.write_text(json.dumps(digest, indent=2))
        
        # Update index
        self._update_digest_index(digest, str(digest_path))
        
        return digest_path
    
    def _update_digest_index(self, digest, path):
        """Update the digest index file."""
        index = {}
        if self.digest_index_file.exists():
            try:
                index = json.loads(self.digest_index_file.read_text())
            except:
                pass
        
        period_key = f"{digest['period']['start'][:10]}_{digest['period']['end'][:10]}"
        index[period_key] = {
            'path': path,
            'summary': digest['summary'],
            'generated_at': digest['generated_at']
        }
        
        self.digest_index_file.write_text(json.dumps(index, indent=2))
    
    def get_recent_digests(self, limit=4):
        """Get most recent digest summaries."""
        index = {}
        if self.digest_index_file.exists():
            try:
                index = json.loads(self.digest_index_file.read_text())
            except:
                pass
        
        digests = []
        for key, data in index.items():
            digests.append({
                'period': key,
                'path': data['path'],
                'summary': data['summary'],
                'generated_at': data['generated_at']
            })
        
        # Sort by generated date, newest first
        digests.sort(key=lambda x: x['generated_at'], reverse=True)
        return digests[:limit]
    
    def generate_current_week_digest(self):
        """Generate digest for the current week."""
        start_date, end_date = self.calculate_date_range(weeks_back=1)
        digest = self.generate_digest_content(start_date, end_date)
        return self.save_digest(digest)
    
    def generate_historical_digest(self, weeks_back=2):
        """Generate digest for a past week."""
        reference = datetime.now() - timedelta(weeks=weeks_back)
        start_date, end_date = self.calculate_date_range(reference, weeks_back=1)
        digest = self.generate_digest_content(start_date, end_date)
        return self.save_digest(digest)
    
    def compare_weeks(self, weeks_ago_1=1, weeks_ago_2=2):
        """Compare wiki activity between two weeks."""
        ref1 = datetime.now() - timedelta(weeks=weeks_ago_1)
        ref2 = datetime.now() - timedelta(weeks=weeks_ago_2)
        
        start1, end1 = self.calculate_date_range(ref1, weeks_back=1)
        start2, end2 = self.calculate_date_range(ref2, weeks_back=1)
        
        digest1 = self.generate_digest_content(start1, end1)
        digest2 = self.generate_digest_content(start2, end2)
        
        return {
            'current_week': {
                'period': f"{start1.date()} to {end1.date()}",
                'summary': digest1['summary']
            },
            'previous_week': {
                'period': f"{start2.date()} to {end2.date()}",
                'summary': digest2['summary']
            },
            'changes': {
                'entries_delta': digest1['summary']['total_entries'] - digest2['summary']['total_entries'],
                'words_delta': digest1['summary']['total_words'] - digest2['summary']['total_words'],
                'links_delta': digest1['summary']['total_links'] - digest2['summary']['total_links']
            }
        }
    
    def get_digest_as_email_html(self, weeks_back=1):
        """Get digest formatted as email HTML."""
        start_date, end_date = self.calculate_date_range(weeks_back=weeks_back)
        digest = self.generate_digest_content(start_date, end_date)
        return self.format_html_digest(digest)


def main():
    """CLI interface for weekly digest generation."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate wiki weekly digest')
    parser.add_argument('--generate', action='store_true', help='Generate digest for current week')
    parser.add_argument('--list', action='store_true', help='List recent digests')
    parser.add_argument('--compare', action='store_true', help='Compare current week to previous')
    parser.add_argument('--email-html', action='store_true', help='Output digest as email HTML')
    parser.add_argument('--weeks-ago', type=int, default=1, help='Weeks back to analyze')
    
    args = parser.parse_args()
    
    digest_gen = WeeklyDigest()
    
    if args.generate:
        print("Generating weekly digest...")
        path = digest_gen.generate_current_week_digest()
        print(f"Digest saved to: {path}")
    
    elif args.list:
        digests = digest_gen.get_recent_digests()
        if digests:
            print("Recent Digests:")
            for d in digests:
                print(f"  - {d['period']}: {d['summary']['total_entries']} entries")
        else:
            print("No digests found")
    
    elif args.compare:
        comparison = digest_gen.compare_weeks()
        print("=== Week-over-Week Comparison ===")
        print(f"Current week ({comparison['current_week']['period']}):")
        print(f"  Entries: {comparison['current_week']['summary']['total_entries']}")
        print(f"  Words: {comparison['current_week']['summary']['total_words']}")
        print(f"\nPrevious week ({comparison['previous_week']['period']}):")
        print(f"  Entries: {comparison['previous_week']['summary']['total_entries']}")
        print(f"  Words: {comparison['previous_week']['summary']['total_words']}")
        print(f"\nChanges:")
        print(f"  Entries: {comparison['changes']['entries_delta']:+d}")
        print(f"  Words: {comparison['changes']['words_delta']:+d}")
    
    elif args.email_html:
        html = digest_gen.get_digest_as_email_html(weeks_back=args.weeks_ago)
        print(html)
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
