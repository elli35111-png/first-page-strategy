"""
LLM Wiki - Auto-Categorize Module
AI-powered topic/concept assignment for wiki entries.
Uses lightweight NLP to analyze text and assign relevant topics/concepts.
"""

import os
import re
import json
import hashlib
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# Configuration
WIKI_DIR = Path(os.path.expanduser('~/first_page_strategy/llm_wiki'))
CONCEPTS_DIR = WIKI_DIR / 'concepts'
CACHE_DIR = WIKI_DIR / 'cache'

# Predefined topic categories for First Page Strategy business
DEFAULT_CATEGORIES = [
    'lead_generation', 'content_marketing', 'seo', 'video_production',
    'client_onboarding', 'pipeline_management', 'social_media', 'email_marketing',
    'analytics', 'conversion_optimization', 'youtube_strategy', 'thumbnail_design',
    'scriptwriting', 'brand_awareness', 'case_studies', 'testimonials',
    'pricing_strategy', 'sales', 'customer_retention', 'workflow_automation'
]

# Keywords mapping for rule-based categorization
CATEGORY_KEYWORDS = {
    'lead_generation': ['lead', 'prospect', 'capture', 'opt-in', 'landing page', 'form', 'cta'],
    'content_marketing': ['content', 'blog', 'article', 'post', 'content calendar', 'topic'],
    'seo': ['seo', 'search engine', 'ranking', 'keywords', 'organic', 'google', 'backlink'],
    'video_production': ['video', 'youtube', 'thumbnail', 'editing', 'production', 'visual'],
    'client_onboarding': ['onboarding', 'welcome', 'new client', 'intake', 'questionnaire'],
    'pipeline_management': ['pipeline', 'stage', 'crm', 'deal', 'follow-up', 'lead'],
    'social_media': ['social', 'instagram', 'facebook', 'twitter', 'linkedin', 'share'],
    'email_marketing': ['email', 'newsletter', 'campaign', 'mailchimp', 'autoresponder'],
    'analytics': ['analytics', 'metrics', 'data', 'tracking', 'insights', 'dashboard'],
    'conversion_optimization': ['conversion', 'optimize', 'ab test', 'split test', 'funnel'],
    'youtube_strategy': ['youtube', 'video', 'views', 'subscribers', 'channel', 'algorithm'],
    'thumbnail_design': ['thumbnail', 'preview', 'visual', 'image', 'bait'],
    'scriptwriting': ['script', 'voiceover', 'narration', 'content', 'hook'],
    'brand_awareness': ['brand', 'awareness', 'recognition', 'identity', 'logo'],
    'case_studies': ['case study', 'success story', 'results', 'client wins'],
    'testimonials': ['testimonial', 'review', 'feedback', 'reference'],
    'pricing_strategy': ['pricing', 'tier', 'package', 'retainer', 'invoice'],
    'sales': ['sales', 'pitch', 'proposal', 'contract', 'close'],
    'customer_retention': ['retention', 'churn', 'renewal', 'upsell', 'loyalty'],
    'workflow_automation': ['automation', 'workflow', 'zapier', 'integration', 'efficient']
}


class AutoCategorizer:
    """AI-powered auto-categorization for wiki entries."""
    
    def __init__(self, cache_dir=CACHE_DIR):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.categories = DEFAULT_CATEGORIES.copy()
        self.category_keywords = CATEGORY_KEYWORDS.copy()
    
    def extract_keywords(self, text):
        """Extract meaningful keywords from text."""
        # Lowercase and clean
        text = text.lower()
        # Remove special characters but keep spaces
        text = re.sub(r'[^\w\s]', ' ', text)
        # Split into words
        words = text.split()
        # Filter short words and common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                      'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
                      'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                      'would', 'could', 'should', 'may', 'might', 'must', 'shall', 'can',
                      'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we',
                      'they', 'what', 'which', 'who', 'when', 'where', 'why', 'how'}
        keywords = [w for w in words if len(w) > 3 and w not in stop_words]
        return set(keywords)
    
    def calculate_category_scores(self, text):
        """Calculate relevance scores for each category based on content."""
        keywords = self.extract_keywords(text)
        scores = defaultdict(float)
        
        for category, category_words in self.category_keywords.items():
            matches = keywords.intersection(category_words)
            if matches:
                # Score based on number of matches
                scores[category] = len(matches) / len(category_words)
        
        return dict(scores)
    
    def suggest_categories(self, text, top_n=3, threshold=0.1):
        """Suggest top N categories for the given text."""
        scores = self.calculate_category_scores(text)
        
        if not scores:
            return []
        
        # Sort by score descending
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        # Filter by threshold and return top N
        suggestions = [(cat, score) for cat, score in sorted_scores 
                       if score >= threshold][:top_n]
        
        return suggestions
    
    def extract_concepts(self, text):
        """Extract potential concept names from text (capitalized phrases)."""
        # Find capitalized phrases (potential proper nouns/concepts)
        pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'
        concepts = re.findall(pattern, text)
        
        # Filter out common words that might be capitalized
        common_filter = {'The', 'This', 'That', 'These', 'Those', 'First', 'Second',
                        'Third', 'One', 'Two', 'Three', 'New', 'Best', 'Top', 'How'}
        concepts = [c for c in concepts if c not in common_filter]
        
        return list(set(concepts))
    
    def extract_entities(self, text):
        """Extract potential entities like emails, URLs, company names."""
        entities = {}
        
        # Extract emails
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        if emails:
            entities['emails'] = emails
        
        # Extract URLs
        urls = re.findall(r'https?://[^\s<>"{}|\\^`\[\]]+', text)
        if urls:
            entities['urls'] = urls
        
        # Extract currency amounts
        amounts = re.findall(r'\$[\d,]+(?:\.\d{2})?', text)
        if amounts:
            entities['amounts'] = amounts
        
        return entities
    
    def categorize_wiki_entry(self, title, content, body_text=''):
        """Full analysis of a wiki entry returning categorization data."""
        full_text = f"{title} {content} {body_text}"
        
        return {
            'title': title,
            'suggested_categories': self.suggest_categories(full_text),
            'extracted_concepts': self.extract_concepts(full_text),
            'entities': self.extract_entities(full_text),
            'keyword_count': len(self.extract_keywords(full_text)),
            'analyzed_at': datetime.now().isoformat()
        }
    
    def update_entry_metadata(self, entry_path, metadata):
        """Update metadata file for a wiki entry."""
        metadata_path = Path(entry_path).with_suffix('.meta.json')
        
        existing = {}
        if metadata_path.exists():
            try:
                existing = json.loads(metadata_path.read_text())
            except:
                pass
        
        # Merge with existing metadata
        existing.update(metadata)
        existing['last_analyzed'] = datetime.now().isoformat()
        
        metadata_path.write_text(json.dumps(existing, indent=2))
        return metadata_path
    
    def scan_and_categorize_wiki(self):
        """Scan all wiki entries and return categorization data."""
        wiki_dir = WIKI_DIR / 'wiki'
        if not wiki_dir.exists():
            return {'entries': [], 'summary': {'total': 0}}
        
        results = []
        for md_file in wiki_dir.glob('*.md'):
            content = md_file.read_text()
            
            # Extract title from first heading or filename
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            title = title_match.group(1) if title_match else md_file.stem
            
            # Get body text (everything after title)
            body = re.sub(r'^#\s+.+$', '', content, count=1, flags=re.MULTILINE).strip()
            
            analysis = self.categorize_wiki_entry(title, content, body)
            analysis['file'] = str(md_file.relative_to(WIKI_DIR))
            
            # Update metadata file
            self.update_entry_metadata(md_file, {
                'categories': [cat for cat, _ in analysis['suggested_categories']],
                'concepts': analysis['extracted_concepts'],
                'auto_categorized': True
            })
            
            results.append(analysis)
        
        return {
            'entries': results,
            'summary': {
                'total': len(results),
                'categories_found': self.get_category_summary(results)
            }
        }
    
    def get_category_summary(self, results):
        """Summarize which categories were found across entries."""
        summary = defaultdict(list)
        for entry in results:
            for cat, score in entry['suggested_categories']:
                summary[cat].append({'title': entry['title'], 'score': score})
        return dict(summary)
    
    def add_custom_category(self, category_name, keywords):
        """Add a custom category with associated keywords."""
        if category_name not in self.categories:
            self.categories.append(category_name)
        self.category_keywords[category_name] = keywords
    
    def get_uncategorized_entries(self):
        """Find wiki entries that don't have categories assigned."""
        wiki_dir = WIKI_DIR / 'wiki'
        uncategorized = []
        
        for md_file in wiki_dir.glob('*.md'):
            metadata_file = md_file.with_suffix('.meta.json')
            if not metadata_file.exists():
                uncategorized.append(str(md_file))
                continue
            
            try:
                metadata = json.loads(metadata_file.read_text())
                if 'categories' not in metadata or not metadata['categories']:
                    uncategorized.append(str(md_file))
            except:
                uncategorized.append(str(md_file))
        
        return uncategorized


def main():
    """CLI interface for auto-categorization."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Auto-categorize wiki entries')
    parser.add_argument('--scan', action='store_true', help='Scan and categorize all wiki entries')
    parser.add_argument('--file', type=str, help='Categorize a specific file')
    parser.add_argument('--text', type=str, help='Categorize provided text')
    parser.add_argument('--top-n', type=int, default=3, help='Number of categories to suggest')
    
    args = parser.parse_args()
    
    categorizer = AutoCategorizer()
    
    if args.scan:
        print("Scanning wiki entries...")
        results = categorizer.scan_and_categorize_wiki()
        print(f"\nTotal entries analyzed: {results['summary']['total']}")
        print("\nCategory summary:")
        for cat, entries in results['summary']['categories_found'].items():
            print(f"  {cat}: {len(entries)} entries")
    
    elif args.file:
        content = Path(args.file).read_text()
        title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        title = title_match.group(1) if title_match else Path(args.file).stem
        result = categorizer.categorize_wiki_entry(title, content)
        print(f"Categories for '{title}':")
        for cat, score in result['suggested_categories'][:args.top_n]:
            print(f"  - {cat} (score: {score:.3f})")
    
    elif args.text:
        result = categorizer.categorize_wiki_entry("Input Text", args.text)
        print("Suggested categories:")
        for cat, score in result['suggested_categories'][:args.top_n]:
            print(f"  - {cat} (score: {score:.3f})")
        print("\nExtracted concepts:", result['extracted_concepts'])
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
