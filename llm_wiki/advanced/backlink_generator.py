"""
LLM Wiki - Backlink Generator Module
Creates bidirectional links between related wiki pages.
Automatically discovers relationships and maintains link indexes.
"""

import os
import re
import json
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# Configuration
WIKI_DIR = Path(os.path.expanduser('~/first_page_strategy/llm_wiki'))
CACHE_DIR = WIKI_DIR / 'cache'


class BacklinkGenerator:
    """Generates and maintains bidirectional links between wiki entries."""
    
    def __init__(self, wiki_dir=None):
        self.wiki_dir = Path(wiki_dir) if wiki_dir else WIKI_DIR / 'wiki'
        self.cache_dir = CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.links_file = self.cache_dir / 'backlinks_index.json'
        
        # Load existing index
        self.index = self._load_index()
    
    def _load_index(self):
        """Load existing backlinks index from cache."""
        if self.links_file.exists():
            try:
                return json.loads(self.links_file.read_text())
            except:
                pass
        return {'links': {}, 'orphans': [], 'last_updated': None}
    
    def _save_index(self):
        """Save backlinks index to cache."""
        self.index['last_updated'] = datetime.now().isoformat()
        self.links_file.write_text(json.dumps(self.index, indent=2))
    
    def extract_wiki_links(self, content):
        """Extract [[wiki-style links]] from content."""
        # Match [[link]] or [[link|display text]]
        pattern = r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]'
        matches = re.findall(pattern, content)
        return matches
    
    def extract_headings(self, content):
        """Extract all headings from content to find linkable sections."""
        pattern = r'^#{1,6}\s+(.+)$'
        return re.findall(pattern, content, re.MULTILINE)
    
    def extract_plain_links(self, content):
        """Extract URLs that point to other wiki pages."""
        # Match relative links to other wiki pages
        pattern = r'\[([^\]]+)\]\(([^)]+\.md)\)]'
        return re.findall(pattern, content)
    
    def build_title_map(self):
        """Build a mapping of titles to filenames for linking."""
        title_map = {}
        filename_map = {}
        
        if not self.wiki_dir.exists():
            return title_map, filename_map
        
        for md_file in self.wiki_dir.glob('*.md'):
            content = md_file.read_text()
            
            # Get title from first heading
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            if title_match:
                title = title_match.group(1).strip()
                title_map[title.lower()] = md_file
                title_map[md_file.stem.lower()] = md_file
            
            filename_map[md_file.stem.lower()] = md_file
        
        return title_map, filename_map
    
    def calculate_text_similarity(self, text1, text2):
        """Simple similarity calculation based on common words."""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def find_related_entries(self, entry_path, all_entries, threshold=0.1):
        """Find entries related to the given entry based on content similarity."""
        content = Path(entry_path).read_text()
        
        # Remove markdown formatting for comparison
        clean_content = re.sub(r'#{1,6}\s+', '', content)
        clean_content = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', clean_content)
        clean_content = re.sub(r'[^\w\s]', ' ', clean_content)
        
        # Get title
        title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else Path(entry_path).stem
        
        related = []
        for other_path in all_entries:
            if other_path == entry_path:
                continue
            
            other_content = Path(other_path).read_text()
            other_title_match = re.search(r'^#\s+(.+)$', other_content, re.MULTILINE)
            other_title = other_title_match.group(1).strip() if other_title_match else Path(other_path).stem
            
            similarity = self.calculate_text_similarity(clean_content, other_content)
            
            if similarity >= threshold:
                related.append({
                    'title': other_title,
                    'path': str(other_path),
                    'similarity': similarity
                })
        
        # Sort by similarity descending
        related.sort(key=lambda x: x['similarity'], reverse=True)
        return related[:10]  # Top 10 related entries
    
    def generate_backlinks_for_entry(self, entry_path, all_entries):
        """Generate backlinks data for a single entry."""
        content = Path(entry_path).read_text()
        
        # Extract existing wiki-style links
        existing_links = self.extract_wiki_links(content)
        
        # Find related entries through content similarity
        related = self.find_related_entries(entry_path, all_entries)
        
        # Extract headings for section-level linking
        headings = self.extract_headings(content)
        
        return {
            'path': str(entry_path),
            'existing_links': [link[0] for link in existing_links],
            'related_entries': related,
            'headings': headings,
            'link_count': len(existing_links)
        }
    
    def generate_backlink_index(self):
        """Generate complete backlink index for all wiki entries."""
        if not self.wiki_dir.exists():
            print("Wiki directory not found")
            return self.index
        
        all_entries = list(self.wiki_dir.glob('*.md'))
        title_map, filename_map = self.build_title_map()
        
        links = {}
        orphans = []
        
        for entry_path in all_entries:
            backlink_data = self.generate_backlinks_for_entry(entry_path, all_entries)
            
            # Get title for the entry
            content = entry_path.read_text()
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            title = title_match.group(1).strip() if title_match else entry_path.stem
            
            links[title] = {
                'path': str(entry_path.relative_to(WIKI_DIR)),
                'backlinks': [],  # Will be populated below
                'forward_links': backlink_data['existing_links'],
                'related': backlink_data['related_entries'],
                'headings': backlink_data['headings']
            }
            
            # Check if this entry has any incoming links
            has_backlinks = False
            for other_path in all_entries:
                if other_path == entry_path:
                    continue
                other_content = other_path.read_text()
                other_links = self.extract_wiki_links(other_content)
                
                # Check if this entry is linked from others
                for link_target, _ in other_links:
                    if link_target.lower() == title.lower() or link_target.lower() == entry_path.stem.lower():
                        has_backlinks = True
                        links[title]['backlinks'].append(Path(other_path).stem)
            
            # Mark orphans (entries with no incoming links except index)
            if not has_backlinks and title.lower() != 'index':
                orphans.append(title)
        
        self.index['links'] = links
        self.index['orphans'] = orphans
        self._save_index()
        
        return self.index
    
    def add_wiki_link(self, source_title, target_title, display_text=None):
        """Add a wiki-style link from source to target."""
        if not self.wiki_dir.exists():
            return False
        
        source_file = None
        for md_file in self.wiki_dir.glob('*.md'):
            content = md_file.read_text()
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            if title_match and title_match.group(1).strip().lower() == source_title.lower():
                source_file = md_file
                break
        
        if not source_file:
            # Try by filename
            source_file = self.wiki_dir / f"{source_title}.md"
            if not source_file.exists():
                return False
        
        content = source_file.read_text()
        
        # Create wiki link
        if display_text:
            link = f"[[{target_title}|{display_text}]]"
        else:
            link = f"[[{target_title}]]"
        
        # Check if link already exists
        if f"[[{target_title}" in content:
            return True  # Link already exists
        
        # Add link at the end of the file or under a related heading
        content += f"\n\nSee also: {link}\n"
        source_file.write_text(content)
        
        # Regenerate index
        self.generate_backlink_index()
        return True
    
    def get_backlinks_for_entry(self, title):
        """Get all backlinks for a specific entry."""
        if title not in self.index['links']:
            # Regenerate index
            self.generate_backlink_index()
        
        if title in self.index['links']:
            return self.index['links'][title].get('backlinks', [])
        return []
    
    def get_related_entries(self, title, limit=5):
        """Get related entries for a specific title."""
        if title not in self.index['links']:
            self.generate_backlink_index()
        
        if title in self.index['links']:
            related = self.index['links'][title].get('related', [])
            return related[:limit]
        return []
    
    def linkify_content(self, content):
        """Convert [[wiki links]] to markdown links based on current wiki structure."""
        title_map, _ = self.build_title_map()
        
        def replace_link(match):
            target = match.group(1)
            display = match.group(2) if match.group(2) else target
            
            # Find the target file
            target_lower = target.lower()
            if target_lower in title_map:
                filename = title_map[target_lower].name
                return f"[{display}]({filename})"
            
            # Create new page link
            return f"[{display}]({target.replace(' ', '_').lower()}.md)"
        
        # Replace wiki-style links with markdown links
        pattern = r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]'
        return re.sub(pattern, replace_link, content)
    
    def generate_link_report(self):
        """Generate a report of all links and relationships."""
        self.generate_backlink_index()
        
        total_entries = len(self.index['links'])
        total_links = sum(len(data['forward_links']) for data in self.index['links'].values())
        total_backlinks = sum(len(data['backlinks']) for data in self.index['links'].values())
        
        return {
            'summary': {
                'total_entries': total_entries,
                'total_forward_links': total_links,
                'total_backlinks': total_backlinks,
                'orphan_pages': len(self.index['orphans']),
                'last_updated': self.index['last_updated']
            },
            'orphans': self.index['orphans'],
            'most_connected': self._get_most_connected(5)
        }
    
    def _get_most_connected(self, limit=5):
        """Get entries with most connections (both forward and back)."""
        connected = []
        for title, data in self.index['links'].items():
            score = len(data['forward_links']) + len(data['backlinks'])
            connected.append({
                'title': title,
                'forward_links': len(data['forward_links']),
                'backlinks': len(data['backlinks']),
                'total_connections': score
            })
        
        connected.sort(key=lambda x: x['total_connections'], reverse=True)
        return connected[:limit]
    
    def remove_orphan_links(self):
        """Remove links to non-existent pages."""
        if not self.wiki_dir.exists():
            return
        
        title_map, _ = self.build_title_map()
        changes_made = 0
        
        for md_file in self.wiki_dir.glob('*.md'):
            content = md_file.read_text()
            original = content
            
            def fix_link(match):
                nonlocal changes_made
                target = match.group(1)
                if target.lower() not in title_map:
                    changes_made += 1
                    return f"~~{match.group(0)}~~"  # Mark as broken
                return match.group(0)
            
            pattern = r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]'
            content = re.sub(pattern, fix_link, content)
            
            if content != original:
                md_file.write_text(content)
        
        return changes_made


def main():
    """CLI interface for backlink generation."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate and manage wiki backlinks')
    parser.add_argument('--generate', action='store_true', help='Generate complete backlink index')
    parser.add_argument('--report', action='store_true', help='Generate link report')
    parser.add_argument('--add-link', nargs=2, metavar=('SOURCE', 'TARGET'), help='Add a link from SOURCE to TARGET')
    parser.add_argument('--backlinks', type=str, help='Show backlinks for a specific entry')
    parser.add_argument('--related', type=str, help='Show related entries for a specific entry')
    parser.add_argument('--orphans', action='store_true', help='List orphan pages (no incoming links)')
    
    args = parser.parse_args()
    
    generator = BacklinkGenerator()
    
    if args.generate:
        print("Generating backlink index...")
        index = generator.generate_backlink_index()
        print(f"Indexed {len(index['links'])} entries")
        print(f"Found {len(index['orphans'])} orphan pages")
    
    elif args.report:
        report = generator.generate_link_report()
        print("=== Backlink Report ===")
        print(f"Total entries: {report['summary']['total_entries']}")
        print(f"Forward links: {report['summary']['total_forward_links']}")
        print(f"Backlinks: {report['summary']['total_backlinks']}")
        print(f"Orphan pages: {report['summary']['orphan_pages']}")
        print("\nMost connected pages:")
        for page in report['most_connected']:
            print(f"  - {page['title']}: {page['total_connections']} connections")
    
    elif args.add_link:
        source, target = args.add_link
        if generator.add_wiki_link(source, target):
            print(f"Added link from '{source}' to '{target}'")
        else:
            print(f"Could not add link - source '{source}' not found")
    
    elif args.backlinks:
        backlinks = generator.get_backlinks_for_entry(args.backlinks)
        print(f"Backlinks for '{args.backlinks}':")
        if backlinks:
            for bl in backlinks:
                print(f"  - {bl}")
        else:
            print("  No backlinks found")
    
    elif args.related:
        related = generator.get_related_entries(args.related)
        print(f"Related entries for '{args.related}':")
        if related:
            for rel in related:
                print(f"  - {rel['title']} (similarity: {rel['similarity']:.2f})")
        else:
            print("  No related entries found")
    
    elif args.orphans:
        generator.generate_backlink_index()
        print("Orphan pages (no incoming links):")
        if generator.index['orphans']:
            for orphan in generator.index['orphans']:
                print(f"  - {orphan}")
        else:
            print("  No orphan pages")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
