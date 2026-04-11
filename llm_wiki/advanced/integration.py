"""
LLM Wiki - Integration Module
Connects the wiki system to pipeline_system.py for auto-ingestion.
Automatically creates wiki entries from new clients, leads, and content.
"""

import os
import sys
import json
import re
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# Configuration
WIKI_DIR = Path(os.path.expanduser('~/first_page_strategy/llm_wiki'))
PIPELINE_DB = os.path.expanduser('~/first_page_strategy/pipeline.db')


class WikiPipelineIntegrator:
    """Integrates wiki with the pipeline CRM system."""
    
    def __init__(self, pipeline_db=None, wiki_dir=None):
        self.pipeline_db = pipeline_db or PIPELINE_DB
        self.wiki_dir = Path(wiki_dir) if wiki_dir else WIKI_DIR / 'wiki'
        self.wiki_dir.mkdir(parents=True, exist_ok=True)
        
        # Import pipeline functions if available
        self._pipeline_functions = None
        
        # Template for client wiki entries
        self.client_template = """# {client_name}

## Overview
- **Company:** {company}
- **Contact:** {email} | {phone}
- **Subscription Tier:** {tier}
- **Monthly Retainer:** ${retainer}
- **Start Date:** {start_date}
- **Client Since:** {created_at}

## Account Notes
{notes}

## Subscription Details
| Feature | {tier_title} |
|---------|-------------|
| Monthly Retainer | ${retainer} |
| Content Items | {content_count} |
| Active Deliverables | {deliverable_count} |

## Content Calendar
{content_calendar}

## Deliverables
{deliverables}

## Communication Log
<!-- Add notes about client interactions here -->

## Related Entries
- [[Client Journey]]
- [[Pipeline Management]]
- [[{tier}_tier_clients]]
"""
        
        # Template for lead wiki entries
        self.lead_template = """# Lead: {lead_name}

## Lead Information
- **Company:** {company}
- **Email:** {email}
- **Phone:** {phone}
- **Source:** {source}
- **Stage:** {stage}
- **Estimated Value:** ${estimated_value}
- **Created:** {created_at}
- **Last Updated:** {updated_at}

## Notes
{notes}

## Follow-up Schedule
- **Next Follow-up:** {follow_up_date}

## Conversion History
<!-- Document conversion attempts and outcomes -->

## Related Entries
- [[Lead Generation]]
- [[Pipeline Management]]
- [[{source}_leads]]
"""
        
        # Template for content item entries
        self.content_template = """# {title}

## Content Details
- **Type:** {content_type}
- **Client:** {client_name}
- **Due Date:** {due_date}
- **Status:** {status}
- **Created:** {created_at}

## Description
{description}

## Production Notes
<!-- Add script, storyboard, and production notes here -->

## Review Feedback
<!-- Document client feedback and revisions -->

## Related Entries
- [[Content Creation]]
- [[Video Production]]
- [[{client_slug}]]
"""
    
    def _load_pipeline_module(self):
        """Lazy load pipeline module."""
        if self._pipeline_functions is None:
            try:
                sys.path.insert(0, str(Path(__file__).parent.parent.parent))
                import pipeline_system as ps
                self._pipeline_functions = ps
            except ImportError as e:
                print(f"Warning: Could not import pipeline_system: {e}")
                return None
        return self._pipeline_functions
    
    def _get_db_connection(self):
        """Get database connection for direct queries."""
        try:
            import sqlite3
            return sqlite3.connect(self.pipeline_db)
        except Exception as e:
            print(f"Database connection error: {e}")
            return None
    
    def _slugify(self, text):
        """Convert text to URL-safe slug."""
        text = text.lower().strip()
        text = re.sub(r'[^\w\s-]', '', text)
        text = re.sub(r'[\s_-]+', '-', text)
        return text
    
    def client_to_wiki_entry(self, client_data):
        """Convert a client record to a wiki entry."""
        # Get content calendar for this client
        content_calendar = []
        deliverables = []
        
        if self.wiki_dir.exists():
            db = self._get_db_connection()
            if db:
                try:
                    cursor = db.cursor()
                    
                    # Get content calendar
                    cursor.execute('''
                        SELECT title, content_type, due_date, status 
                        FROM content_calendar 
                        WHERE client_id = ?
                        ORDER BY due_date
                    ''', (client_data['id'],))
                    content_calendar = cursor.fetchall()
                    
                    # Get deliverables
                    cursor.execute('''
                        SELECT title, description, due_date, status 
                        FROM deliverables 
                        WHERE client_id = ?
                        ORDER BY due_date
                    ''', (client_data['id'],))
                    deliverables = cursor.fetchall()
                finally:
                    db.close()
        
        # Format content calendar
        if content_calendar:
            content_md = "\n".join([f"- [{status}] {title} (due: {due_date})" 
                                   for title, _, due_date, status in content_calendar])
        else:
            content_md = "_No content scheduled_"
        
        # Format deliverables
        if deliverables:
            deliverable_md = "\n".join([f"- [{status}] {title}" 
                                        for title, _, due_date, status in deliverables])
        else:
            deliverable_md = "_No active deliverables_"
        
        tier_titles = {
            'starter': 'Starter',
            'professional': 'Professional', 
            'enterprise': 'Enterprise'
        }
        
        notes = client_data.get('notes', '_No notes_')
        if not notes:
            notes = '_No notes_'
        
        content = self.client_template.format(
            client_name=client_data.get('first_name', '') + ' ' + client_data.get('last_name', ''),
            company=client_data.get('company', 'N/A'),
            email=client_data.get('email', 'N/A'),
            phone=client_data.get('phone', 'N/A'),
            tier=client_data.get('subscription_tier', 'starter').upper(),
            tier_title=tier_titles.get(client_data.get('subscription_tier', 'starter'), 'Standard'),
            retainer=client_data.get('monthly_retainer', 0),
            start_date=client_data.get('start_date', 'N/A')[:10],
            created_at=client_data.get('created_at', 'N/A'),
            notes=notes,
            content_count=len(content_calendar),
            deliverable_count=len(deliverables),
            content_calendar=content_md,
            deliverables=deliverable_md
        )
        
        return content
    
    def lead_to_wiki_entry(self, lead_data):
        """Convert a lead record to a wiki entry."""
        follow_up = lead_data.get('follow_up_date', 'Not scheduled')
        if follow_up:
            follow_up = follow_up[:10]
        
        notes = lead_data.get('notes', '_No notes_')
        if not notes:
            notes = '_No notes_'
        
        content = self.lead_template.format(
            lead_name=lead_data.get('first_name', '') + ' ' + lead_data.get('last_name', ''),
            company=lead_data.get('company', 'N/A'),
            email=lead_data.get('email', 'N/A'),
            phone=lead_data.get('phone', 'N/A'),
            source=lead_data.get('source', 'unknown'),
            stage=lead_data.get('stage', 'lead'),
            estimated_value=lead_data.get('estimated_value', 0),
            created_at=lead_data.get('created_at', 'N/A'),
            updated_at=lead_data.get('updated_at', 'N/A'),
            notes=notes,
            follow_up_date=follow_up or 'Not scheduled'
        )
        
        return content
    
    def content_to_wiki_entry(self, content_data, client_name='Unknown Client'):
        """Convert a content calendar item to a wiki entry."""
        description = content_data.get('description', '_No description_')
        if not description:
            description = '_No description_'
        
        content = self.content_template.format(
            title=content_data.get('title', 'Untitled'),
            content_type=content_data.get('content_type', 'blog_post'),
            client_name=client_name,
            due_date=content_data.get('due_date', 'N/A')[:10],
            status=content_data.get('status', 'pending'),
            created_at=content_data.get('created_at', 'N/A'),
            description=description,
            client_slug=self._slugify(client_name)
        )
        
        return content
    
    def create_wiki_entry(self, title, content, category=None):
        """Create a new wiki entry."""
        filename = self._slugify(title) + '.md'
        filepath = self.wiki_dir / filename
        
        # Handle duplicate filenames
        counter = 1
        while filepath.exists():
            filename = f"{self._slugify(title)}_{counter}.md"
            filepath = self.wiki_dir / filename
            counter += 1
        
        filepath.write_text(content)
        
        # Create metadata file
        metadata = {
            'title': title,
            'created_at': datetime.now().isoformat(),
            'auto_generated': True,
            'source': 'pipeline_integration'
        }
        if category:
            metadata['categories'] = [category]
        
        metadata_path = filepath.with_suffix('.meta.json')
        metadata_path.write_text(json.dumps(metadata, indent=2))
        
        return filepath
    
    def sync_new_clients(self):
        """Sync all new clients since last check."""
        ps = self._load_pipeline_module()
        if not ps:
            return {'synced': 0, 'errors': ['Could not load pipeline module']}
        
        db = self._get_db_connection()
        if not db:
            return {'synced': 0, 'errors': ['Could not connect to database']}
        
        synced = []
        errors = []
        
        try:
            cursor = db.cursor()
            
            # Get clients with no wiki entry
            cursor.execute('''
                SELECT c.* FROM clients c
                LEFT JOIN wiki_entries w ON c.id = w.client_id AND w.entry_type = 'client'
                WHERE w.id IS NULL
            ''')
            
            clients = cursor.fetchall()
            
            for client in clients:
                try:
                    client_dict = {
                        'id': client[0],
                        'first_name': client[1],
                        'last_name': client[2],
                        'email': client[3],
                        'phone': client[4],
                        'company': client[5],
                        'subscription_tier': client[6],
                        'monthly_retainer': client[7],
                        'start_date': client[8],
                        'notes': client[9],
                        'created_at': client[10],
                        'updated_at': client[11]
                    }
                    
                    content = self.client_to_wiki_entry(client_dict)
                    title = f"{client_dict['first_name']} {client_dict['last_name']}"
                    filepath = self.create_wiki_entry(title, content, 'client')
                    
                    # Record in wiki_entries table
                    cursor.execute('''
                        INSERT INTO wiki_entries (client_id, entry_type, wiki_path, created_at)
                        VALUES (?, 'client', ?, ?)
                    ''', (client[0], str(filepath.relative_to(WIKI_DIR)), datetime.now().isoformat()))
                    
                    synced.append(title)
                    
                except Exception as e:
                    errors.append(f"Client {client[1]} {client[2]}: {str(e)}")
            
            db.commit()
            
        finally:
            db.close()
        
        return {'synced': len(synced), 'entries': synced, 'errors': errors}
    
    def sync_new_leads(self, stage=None):
        """Sync new or stage-specific leads to wiki."""
        db = self._get_db_connection()
        if not db:
            return {'synced': 0, 'errors': ['Could not connect to database']}
        
        synced = []
        errors = []
        
        try:
            cursor = db.cursor()
            
            query = '''
                SELECT l.* FROM leads l
                LEFT JOIN wiki_entries w ON l.id = w.lead_id AND w.entry_type = 'lead'
                WHERE w.id IS NULL AND l.converted_to_client_id IS NULL
            '''
            
            if stage:
                query += f' AND l.stage = "{stage}"'
            
            cursor.execute(query)
            leads = cursor.fetchall()
            
            for lead in leads:
                try:
                    lead_dict = {
                        'id': lead[0],
                        'first_name': lead[1],
                        'last_name': lead[2],
                        'email': lead[3],
                        'phone': lead[4],
                        'company': lead[5],
                        'source': lead[6],
                        'stage': lead[7],
                        'estimated_value': lead[8],
                        'notes': lead[9],
                        'follow_up_date': lead[10],
                        'created_at': lead[11],
                        'updated_at': lead[12]
                    }
                    
                    content = self.lead_to_wiki_entry(lead_dict)
                    title = f"Lead: {lead_dict['first_name']} {lead_dict['last_name']}"
                    filepath = self.create_wiki_entry(title, content, 'lead')
                    
                    # Record in wiki_entries table
                    cursor.execute('''
                        INSERT INTO wiki_entries (lead_id, entry_type, wiki_path, created_at)
                        VALUES (?, 'lead', ?, ?)
                    ''', (lead[0], str(filepath.relative_to(WIKI_DIR)), datetime.now().isoformat()))
                    
                    synced.append(title)
                    
                except Exception as e:
                    errors.append(f"Lead {lead[1]} {lead[2]}: {str(e)}")
            
            db.commit()
            
        finally:
            db.close()
        
        return {'synced': len(synced), 'entries': synced, 'errors': errors}
    
    def sync_content_calendar(self, status=None):
        """Sync content calendar items to wiki."""
        db = self._get_db_connection()
        if not db:
            return {'synced': 0, 'errors': ['Could not connect to database']}
        
        synced = []
        errors = []
        
        try:
            cursor = db.cursor()
            
            query = '''
                SELECT cc.*, c.first_name || ' ' || c.last_name as client_name
                FROM content_calendar cc
                JOIN clients c ON cc.client_id = c.id
                LEFT JOIN wiki_entries w ON cc.id = w.content_id AND w.entry_type = 'content'
                WHERE w.id IS NULL
            '''
            
            if status:
                query += f' AND cc.status = "{status}"'
            
            cursor.execute(query)
            items = cursor.fetchall()
            
            for item in items:
                try:
                    item_dict = {
                        'id': item[0],
                        'client_id': item[1],
                        'title': item[2],
                        'content_type': item[3],
                        'description': item[4],
                        'due_date': item[5],
                        'status': item[6],
                        'created_at': item[7],
                        'updated_at': item[8]
                    }
                    
                    content = self.content_to_wiki_entry(item_dict, item[10])
                    filepath = self.create_wiki_entry(item_dict['title'], content, 'content')
                    
                    # Record in wiki_entries table
                    cursor.execute('''
                        INSERT INTO wiki_entries (content_id, entry_type, wiki_path, created_at)
                        VALUES (?, 'content', ?, ?)
                    ''', (item[0], str(filepath.relative_to(WIKI_DIR)), datetime.now().isoformat()))
                    
                    synced.append(item_dict['title'])
                    
                except Exception as e:
                    errors.append(f"Content {item[2]}: {str(e)}")
            
            db.commit()
            
        finally:
            db.close()
        
        return {'synced': len(synced), 'entries': synced, 'errors': errors}
    
    def full_sync(self):
        """Perform full sync of all pipeline data to wiki."""
        print("Starting full pipeline-to-wiki sync...")
        
        results = {
            'clients': self.sync_new_clients(),
            'leads': self.sync_new_leads(),
            'content': self.sync_content_calendar()
        }
        
        total = sum(r['synced'] for r in results.values())
        total_errors = sum(len(r['errors']) for r in results.values())
        
        print(f"\nSync complete: {total} entries created, {total_errors} errors")
        
        return results
    
    def create_wiki_entries_table(self):
        """Create table to track wiki-pipeline relationships."""
        db = self._get_db_connection()
        if not db:
            return False
        
        try:
            cursor = db.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS wiki_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_id INTEGER,
                    lead_id INTEGER,
                    content_id INTEGER,
                    entry_type TEXT NOT NULL,
                    wiki_path TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (client_id) REFERENCES clients(id),
                    FOREIGN KEY (lead_id) REFERENCES leads(id),
                    FOREIGN KEY (content_id) REFERENCES content_calendar(id)
                )
            ''')
            db.commit()
            return True
        finally:
            db.close()


def main():
    """CLI interface for pipeline-wiki integration."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Integrate wiki with pipeline system')
    parser.add_argument('--sync-all', action='store_true', help='Full sync of all pipeline data')
    parser.add_argument('--sync-clients', action='store_true', help='Sync new clients')
    parser.add_argument('--sync-leads', action='store_true', help='Sync new leads')
    parser.add_argument('--sync-content', action='store_true', help='Sync content calendar')
    parser.add_argument('--stage', type=str, help='Filter leads by stage')
    parser.add_argument('--status', type=str, help='Filter content by status')
    parser.add_argument('--init-db', action='store_true', help='Initialize wiki_entries table')
    
    args = parser.parse_args()
    
    integrator = WikiPipelineIntegrator()
    
    if args.init_db:
        if integrator.create_wiki_entries_table():
            print("Database table created successfully")
        else:
            print("Failed to create database table")
    
    elif args.sync_all:
        results = integrator.full_sync()
        print("\nResults:")
        print(f"  Clients: {results['clients']['synced']} synced")
        print(f"  Leads: {results['leads']['synced']} synced")
        print(f"  Content: {results['content']['synced']} synced")
    
    elif args.sync_clients:
        result = integrator.sync_new_clients()
        print(f"Synced {result['synced']} clients")
        if result['errors']:
            print("Errors:", result['errors'])
    
    elif args.sync_leads:
        result = integrator.sync_new_leads(stage=args.stage)
        print(f"Synced {result['synced']} leads")
        if result['errors']:
            print("Errors:", result['errors'])
    
    elif args.sync_content:
        result = integrator.sync_content_calendar(status=args.status)
        print(f"Synced {result['synced']} content items")
        if result['errors']:
            print("Errors:", result['errors'])
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
