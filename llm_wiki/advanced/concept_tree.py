"""
LLM Wiki - Concept Tree Module
Hierarchical concept browser that organizes wiki entries into a tree structure.
Supports multiple hierarchy types and provides navigation utilities.
"""

import os
import json
import re
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# Configuration
WIKI_DIR = Path(os.path.expanduser('~/first_page_strategy/llm_wiki'))
CONCEPTS_DIR = WIKI_DIR / 'concepts'
CACHE_DIR = WIKI_DIR / 'cache'


class ConceptTree:
    """Hierarchical concept browser for wiki entries."""
    
    def __init__(self, wiki_dir=None, concepts_dir=None):
        self.wiki_dir = Path(wiki_dir) if wiki_dir else WIKI_DIR / 'wiki'
        self.concepts_dir = Path(concepts_dir) if concepts_dir else CONCEPTS_DIR
        self.cache_dir = CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Default hierarchy structure for First Page Strategy
        self.default_hierarchy = {
            'client_journey': {
                'label': 'Client Journey',
                'children': ['lead_generation', 'qualification', 'proposal', 'contract', 'onboarding']
            },
            'content_operations': {
                'label': 'Content Operations',
                'children': ['content_creation', 'video_production', 'distribution', 'analytics']
            },
            'business_development': {
                'label': 'Business Development',
                'children': ['sales', 'marketing', 'partnerships', 'referrals']
            },
            'tools_systems': {
                'label': 'Tools & Systems',
                'children': ['software', 'automation', 'templates', 'workflows']
            },
            'knowledge_base': {
                'label': 'Knowledge Base',
                'children': ['best_practices', 'case_studies', 'lessons_learned', 'faq']
            }
        }
        
        self.hierarchy_file = self.cache_dir / 'concept_hierarchy.json'
        self.tree_file = self.cache_dir / 'concept_tree.json'
    
    def load_hierarchy(self):
        """Load or initialize hierarchy structure."""
        if self.hierarchy_file.exists():
            try:
                return json.loads(self.hierarchy_file.read_text())
            except:
                pass
        return self.default_hierarchy.copy()
    
    def save_hierarchy(self, hierarchy):
        """Save hierarchy structure."""
        self.hierarchy_file.write_text(json.dumps(hierarchy, indent=2))
    
    def build_entry_index(self):
        """Build index of all wiki entries with their metadata."""
        index = {}
        
        if not self.wiki_dir.exists():
            return index
        
        for md_file in self.wiki_dir.glob('*.md'):
            content = md_file.read_text()
            
            # Extract title
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            title = title_match.group(1).strip() if title_match else md_file.stem
            
            # Extract categories from metadata
            categories = []
            metadata_file = md_file.with_suffix('.meta.json')
            if metadata_file.exists():
                try:
                    metadata = json.loads(metadata_file.read_text())
                    categories = metadata.get('categories', [])
                except:
                    pass
            
            # Extract headings for sections
            headings = re.findall(r'^#{1,6}\s+(.+)$', content, re.MULTILINE)
            
            index[md_file.stem.lower()] = {
                'title': title,
                'path': str(md_file.relative_to(WIKI_DIR)),
                'categories': categories,
                'headings': headings,
                'sections': self._extract_sections(content)
            }
        
        return index
    
    def _extract_sections(self, content):
        """Extract sections from content for granular linking."""
        sections = {}
        current_heading = None
        current_content = []
        
        for line in content.split('\n'):
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            if heading_match:
                if current_heading:
                    sections[current_heading] = '\n'.join(current_content).strip()
                current_heading = heading_match.group(2).strip()
                current_content = []
            else:
                if current_heading:
                    current_content.append(line)
        
        if current_heading:
            sections[current_heading] = '\n'.join(current_content).strip()
        
        return sections
    
    def infer_hierarchy_from_content(self, entry_index):
        """Automatically infer hierarchy based on content categories."""
        hierarchy = defaultdict(list)
        
        for entry_key, entry_data in entry_index.items():
            for category in entry_data['categories']:
                hierarchy[category].append(entry_data['title'])
        
        return dict(hierarchy)
    
    def build_concept_tree(self, hierarchy=None):
        """Build complete concept tree structure."""
        if hierarchy is None:
            hierarchy = self.load_hierarchy()
        
        entry_index = self.build_entry_index()
        tree = {
            'root': {
                'label': 'First Page Strategy Wiki',
                'type': 'root',
                'children': {}
            },
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'total_entries': len(entry_index),
                'hierarchy_type': 'manual'
            }
        }
        
        # Build tree from hierarchy
        def add_to_tree(parent, items):
            for item_key in items:
                item_lower = item_key.lower().replace(' ', '_')
                
                # Check if there's a wiki entry for this
                entry = entry_index.get(item_lower, {})
                
                node = {
                    'label': item_key.replace('_', ' ').title(),
                    'type': 'concept',
                    'entry': entry.get('title'),
                    'path': entry.get('path'),
                    'categories': entry.get('categories', []),
                    'children': {}
                }
                
                # Check if this item has children in the hierarchy
                if item_lower in hierarchy:
                    child_items = hierarchy[item_lower].get('children', [])
                    node['children'] = add_to_tree(node, child_items)
                
                parent[item_key] = node
        
        # Add each top-level category
        for category_key, category_data in hierarchy.items():
            if isinstance(category_data, dict) and 'children' in category_data:
                add_to_tree(tree['root']['children'], [category_key])
            else:
                add_to_tree(tree['root']['children'], [category_key])
        
        self.tree_file.write_text(json.dumps(tree, indent=2))
        return tree
    
    def get_tree_as_nested_dict(self):
        """Get tree as a nested dictionary for easy navigation."""
        if self.tree_file.exists():
            try:
                return json.loads(self.tree_file.read_text())
            except:
                pass
        return self.build_concept_tree()
    
    def render_tree_text(self, max_depth=3, indent=0):
        """Render tree as indented text for CLI display."""
        tree = self.get_tree_as_nested_dict()
        lines = []
        
        def render_node(node, depth, prefix=""):
            if depth > max_depth:
                return
            
            label = node.get('label', 'Unnamed')
            node_type = node.get('type', 'unknown')
            
            if node_type == 'root':
                lines.append(label)
            else:
                connector = "└── " if prefix else ""
                lines.append(f"{prefix}{connector}{label}")
                
                if node.get('entry'):
                    lines.append(f"{prefix}    → {node['entry']}")
            
            children = node.get('children', {})
            items = list(children.items())
            for i, (key, child) in enumerate(items):
                is_last = i == len(items) - 1
                new_prefix = prefix + ("    " if is_last else "│   ")
                render_node(child, depth + 1, new_prefix)
        
        render_node(tree['root'], 0)
        return '\n'.join(lines)
    
    def get_breadcrumbs(self, entry_title):
        """Get breadcrumb path for an entry."""
        tree = self.get_tree_as_nested_dict()
        breadcrumbs = []
        
        def find_path(node, path):
            if node.get('entry') and node['entry'].lower() == entry_title.lower():
                return path + [node['label']]
            
            for key, child in node.get('children', {}).items():
                result = find_path(child, path + [node.get('label', 'Root')])
                if result:
                    return result
            
            return None
        
        path = find_path(tree['root'], [])
        if path:
            return ['Home'] + path
        return [entry_title]
    
    def find_entry_path(self, entry_title):
        """Find the path to an entry in the tree."""
        tree = self.get_tree_as_nested_dict()
        
        def search(node):
            if node.get('entry') and node['entry'].lower() == entry_title.lower():
                return [node]
            
            for key, child in node.get('children', {}).items():
                result = search(child)
                if result:
                    return [node] + result
            
            return None
        
        result = search(tree['root'])
        return result if result else []
    
    def get_siblings(self, entry_title):
        """Get sibling entries at the same level."""
        path = self.find_entry_path(entry_title)
        if len(path) < 2:
            return []
        
        parent = path[-2]
        siblings = []
        
        for key, child in parent.get('children', {}).items():
            if child.get('entry') and child['entry'].lower() != entry_title.lower():
                siblings.append({
                    'title': child['entry'],
                    'path': child.get('path')
                })
        
        return siblings
    
    def get_children(self, entry_title):
        """Get child entries under a given entry."""
        tree = self.get_tree_as_nested_dict()
        
        def search(node):
            if node.get('entry') and node['entry'].lower() == entry_title.lower():
                return node.get('children', {})
            
            for key, child in node.get('children', {}).items():
                result = search(child)
                if result:
                    return result
        
        children = search(tree['root'])
        result = []
        
        for key, child in children.items():
            if child.get('entry'):
                result.append({
                    'title': child['entry'],
                    'path': child.get('path')
                })
        
        return result
    
    def add_custom_hierarchy(self, hierarchy_config):
        """Add custom hierarchy structure."""
        current = self.load_hierarchy()
        current.update(hierarchy_config)
        self.save_hierarchy(current)
        self.build_concept_tree()
    
    def regenerate_tree(self):
        """Regenerate the concept tree from current wiki content."""
        entry_index = self.build_entry_index()
        hierarchy = self.load_hierarchy()
        
        # Try to infer hierarchy if empty
        if not hierarchy or all(not v for v in hierarchy.values()):
            hierarchy = self.infer_hierarchy_from_content(entry_index)
        
        return self.build_concept_tree(hierarchy)
    
    def export_tree_html(self, output_file=None):
        """Export tree as HTML for web display."""
        tree = self.get_tree_as_nested_dict()
        
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Concept Tree - First Page Strategy Wiki</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
               padding: 20px; background: #f5f5f5; }
        .tree { background: white; border-radius: 8px; padding: 20px; max-width: 800px; margin: 0 auto; }
        .node { margin: 10px 0; }
        .node-label { font-weight: bold; color: #333; }
        .entry-link { color: #0066cc; text-decoration: none; margin-left: 10px; }
        .entry-link:hover { text-decoration: underline; }
        .children { margin-left: 30px; border-left: 1px solid #ddd; padding-left: 15px; }
        .breadcrumb { color: #666; font-size: 0.9em; margin-bottom: 20px; }
        .breadcrumb a { color: #0066cc; text-decoration: none; }
    </style>
</head>
<body>
    <div class="tree">
        <h1>First Page Strategy - Concept Tree</h1>
        <p class="breadcrumb">Navigate the wiki by topic hierarchy</p>
"""
        
        def render_html_node(node, depth=0):
            nonlocal html
            label = node.get('label', 'Unnamed')
            entry = node.get('entry')
            children = node.get('children', {})
            
            indent = "  " * (depth + 1)
            
            if depth == 0:
                html += f"{indent}<div class='node'>\n"
                html += f"{indent}  <span class='node-label'>{label}</span>\n"
            else:
                html += f"{indent}<div class='node'>\n"
                html += f"{indent}  <span class='node-label'>{label}</span>\n"
            
            if entry:
                path = node.get('path', '#')
                html += f"{indent}  <a class='entry-link' href='{path}'>📄 {entry}</a>\n"
            
            if children:
                html += f"{indent}  <div class='children'>\n"
                for key, child in children.items():
                    render_html_node(child, depth + 2)
                html += f"{indent}  </div>\n"
            
            html += f"{indent}</div>\n"
        
        render_html_node(tree['root'])
        
        html += """
    </div>
</body>
</html>"""
        
        if output_file:
            Path(output_file).write_text(html)
        
        return html


def main():
    """CLI interface for concept tree operations."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Manage wiki concept tree')
    parser.add_argument('--build', action='store_true', help='Build concept tree from wiki entries')
    parser.add_argument('--display', action='store_true', help='Display tree in text format')
    parser.add_argument('--breadcrumbs', type=str, help='Get breadcrumbs for an entry')
    parser.add_argument('--siblings', type=str, help='Get siblings of an entry')
    parser.add_argument('--children', type=str, help='Get children of an entry')
    parser.add_argument('--export-html', type=str, help='Export tree as HTML to specified file')
    parser.add_argument('--depth', type=int, default=3, help='Maximum tree depth to display')
    
    args = parser.parse_args()
    
    tree_manager = ConceptTree()
    
    if args.build:
        print("Building concept tree...")
        tree = tree_manager.regenerate_tree()
        print(f"Tree built with {tree['metadata']['total_entries']} entries")
    
    elif args.display:
        print(tree_manager.render_tree_text(max_depth=args.depth))
    
    elif args.breadcrumbs:
        crumbs = tree_manager.get_breadcrumbs(args.breadcrumbs)
        print(" → ".join(crumbs))
    
    elif args.siblings:
        siblings = tree_manager.get_siblings(args.siblings)
        if siblings:
            print(f"Siblings of '{args.siblings}':")
            for s in siblings:
                print(f"  - {s['title']}")
        else:
            print("No siblings found")
    
    elif args.children:
        children = tree_manager.get_children(args.children)
        if children:
            print(f"Children of '{args.children}':")
            for c in children:
                print(f"  - {c['title']}")
        else:
            print("No children found")
    
    elif args.export_html:
        tree_manager.export_tree_html(args.export_html)
        print(f"HTML exported to {args.export_html}")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
