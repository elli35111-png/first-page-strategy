"""
First Page Strategy - YouTube Integration Module
Provides YouTube API integration for publishing videos and retrieving analytics.
Uses Google APIs via Zapier SDK patterns for automation workflows.
"""

import os
import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List, Any

# YouTube API Configuration
# In production, use environment variables or a secure config system
YOUTUBE_API_KEY = os.environ.get('YOUTUBE_API_KEY', '')
YOUTUBE_CLIENT_ID = os.environ.get('YOUTUBE_CLIENT_ID', '')
YOUTUBE_CLIENT_SECRET = os.environ.get('YOUTUBE_CLIENT_SECRET', '')
YOUTUBE_REFRESH_TOKEN = os.environ.get('YOUTUBE_REFRESH_TOKEN', '')

# Zapier Webhook URL for automation triggers
ZAPIER_WEBHOOK_URL = os.environ.get('ZAPIER_WEBHOOK_URL', '')

DATABASE = Path.home() / 'first_page_strategy' / 'pipeline.db'


def get_db_connection():
    """Get database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def save_video_record(video_id: str, title: str, description: str, tags: List[str],
                      thumbnail_url: str = None, status: str = 'uploaded',
                      client_id: int = None, content_id: int = None):
    """Save a published video record to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS youtube_videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            tags TEXT,
            thumbnail_url TEXT,
            status TEXT DEFAULT 'uploaded',
            client_id INTEGER,
            content_id INTEGER,
            published_at TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (client_id) REFERENCES clients(id),
            FOREIGN KEY (content_id) REFERENCES content_calendar(id)
        )
    ''')
    
    # Check if video already exists
    cursor.execute('SELECT id FROM youtube_videos WHERE video_id = ?', (video_id,))
    existing = cursor.fetchone()
    
    if existing:
        # Update existing record
        cursor.execute('''
            UPDATE youtube_videos 
            SET title = ?, description = ?, tags = ?, thumbnail_url = ?, status = ?, updated_at = ?
            WHERE video_id = ?
        ''', (title, description, json.dumps(tags), thumbnail_url, status, now, video_id))
    else:
        # Insert new record
        cursor.execute('''
            INSERT INTO youtube_videos 
            (video_id, title, description, tags, thumbnail_url, status, client_id, content_id, published_at, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (video_id, title, description, json.dumps(tags), thumbnail_url, status, 
              client_id, content_id, now, now, now))
    
    conn.commit()
    conn.close()
    return video_id


def get_published_videos(client_id: int = None, limit: int = 50) -> List[Dict]:
    """Get published video records from the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if client_id:
        cursor.execute('''
            SELECT yv.*, c.company as client_company, c.first_name || ' ' || c.last_name as client_name
            FROM youtube_videos yv
            LEFT JOIN clients c ON yv.client_id = c.id
            WHERE yv.client_id = ?
            ORDER BY yv.published_at DESC
            LIMIT ?
        ''', (client_id, limit))
    else:
        cursor.execute('''
            SELECT yv.*, c.company as client_company, c.first_name || ' ' || c.last_name as client_name
            FROM youtube_videos yv
            LEFT JOIN clients c ON yv.client_id = c.id
            ORDER BY yv.published_at DESC
            LIMIT ?
        ''', (limit,))
    
    videos = []
    for row in cursor.fetchall():
        video = dict(row)
        if video.get('tags'):
            video['tags'] = json.loads(video['tags'])
        videos.append(video)
    
    conn.close()
    return videos


class YouTubePublisher:
    """
    YouTube publisher using Google API client patterns.
    Supports Zapier SDK integration for automation workflows.
    """
    
    def __init__(self, api_key: str = None, client_id: str = None, 
                 client_secret: str = None, refresh_token: str = None):
        """Initialize YouTube publisher with API credentials."""
        self.api_key = api_key or YOUTUBE_API_KEY
        self.client_id = client_id or YOUTUBE_CLIENT_ID
        self.client_secret = client_secret or YOUTUBE_CLIENT_SECRET
        self.refresh_token = refresh_token or YOUTUBE_REFRESH_TOKEN
        self._access_token = None
        self._token_expiry = None
    
    def _get_access_token(self) -> str:
        """Get or refresh OAuth2 access token."""
        if self._access_token and self._token_expiry:
            if datetime.now() < self._token_expiry:
                return self._access_token
        
        # In production, use google-auth library to refresh token
        # This is a simplified implementation
        if not self.refresh_token:
            raise ValueError("Refresh token not configured. Set YOUTUBE_REFRESH_TOKEN environment variable.")
        
        # Token refresh logic would go here
        # For now, return a placeholder
        self._access_token = "refreshed_token_placeholder"
        self._token_expiry = datetime.now() + timedelta(hours=1)
        return self._access_token
    
    def _make_api_request(self, endpoint: str, method: str = 'GET', 
                          data: dict = None) -> dict:
        """Make a request to YouTube Data API."""
        import urllib.request
        import urllib.parse
        
        base_url = "https://www.googleapis.com/youtube/v3"
        url = f"{base_url}/{endpoint}"
        
        headers = {
            'Authorization': f'Bearer {self._get_access_token()}',
            'Content-Type': 'application/json'
        }
        
        if data:
            body = json.dumps(data).encode('utf-8')
            req = urllib.request.Request(url, data=body, headers=headers, method=method)
        else:
            req = urllib.request.Request(url, headers=headers, method=method)
        
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8') if e.fp else ''
            raise Exception(f"YouTube API error {e.code}: {error_body}")
        except Exception as e:
            raise Exception(f"YouTube API request failed: {str(e)}")
    
    def update_video_description(self, video_id: str, description: str) -> dict:
        """
        Update video description using YouTube Data API.
        
        Args:
            video_id: YouTube video ID
            description: New description text
        
        Returns:
            API response dict
        """
        data = {
            'id': video_id,
            'snippet': {
                'description': description
            }
        }
        return self._make_api_request('videos', method='PUT', data=data)
    
    def set_video_thumbnail(self, video_id: str, thumbnail_url: str) -> dict:
        """
        Set video thumbnail from a URL.
        
        Args:
            video_id: YouTube video ID
            thumbnail_url: Public URL of thumbnail image
        
        Returns:
            API response dict
        """
        # First upload the thumbnail
        import urllib.request
        import urllib.parse
        
        base_url = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set"
        url = f"{base_url}?videoId={video_id}"
        
        headers = {
            'Authorization': f'Bearer {self._get_access_token()}',
            'Content-Type': 'image/jpeg'
        }
        
        try:
            # Download image and upload as thumbnail
            with urllib.request.urlopen(thumbnail_url, timeout=30) as response:
                image_data = response.read()
            
            req = urllib.request.Request(url, data=image_data, headers=headers, method='POST')
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except Exception as e:
            raise Exception(f"Thumbnail upload failed: {str(e)}")
    
    def get_video_analytics(self, video_id: str, start_date: str = None,
                            end_date: str = None) -> dict:
        """
        Get analytics for a video.
        
        Args:
            video_id: YouTube video ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
        
        Returns:
            Analytics data dict
        """
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        # YouTube Analytics API request
        data = {
            'ids': 'channel==MINE',
            'startDate': start_date,
            'endDate': end_date,
            'metrics': 'views,likes,comments,shares,estimatedMinutesWatched,averageViewDuration',
            'filters': f'video=={video_id}'
        }
        
        return self._make_api_request('reports', method='POST', data=data)
    
    def get_channel_statistics(self) -> dict:
        """Get overall channel statistics."""
        return self._make_api_request('channels?part=statistics,snippet&mine=true')
    
    def search_videos(self, query: str, max_results: int = 10) -> List[dict]:
        """
        Search for videos on YouTube.
        
        Args:
            query: Search query
            max_results: Maximum number of results
        
        Returns:
            List of video info dicts
        """
        params = urllib.parse.urlencode({
            'part': 'snippet',
            'q': query,
            'type': 'video',
            'maxResults': max_results,
            'key': self.api_key
        })
        
        result = self._make_api_request(f'search?{params}')
        return result.get('items', [])


class ZapierYouTubeIntegration:
    """
    Zapier SDK integration for YouTube workflows.
    Provides automation triggers and actions for video publishing pipeline.
    """
    
    def __init__(self, webhook_url: str = None):
        """Initialize with Zapier webhook URL."""
        self.webhook_url = webhook_url or ZAPIER_WEBHOOK_URL
        self.supported_triggers = [
            'video_uploaded',
            'video_published',
            'thumbnail_generated',
            'analytics_updated',
            'content_approved'
        ]
        self.supported_actions = [
            'publish_to_youtube',
            'update_video_metadata',
            'fetch_analytics',
            'send_notification',
            'update_crm_record'
        ]
    
    def _send_webhook(self, event: str, data: dict) -> dict:
        """Send event data to Zapier webhook."""
        import urllib.request
        import urllib.parse
        
        payload = {
            'event': event,
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        
        if not self.webhook_url:
            # Log locally if no webhook configured
            print(f"[Zapier Webhook] Event: {event}")
            print(f"[Zapier Webhook] Data: {json.dumps(data, indent=2)}")
            return {'status': 'simulated', 'event': event}
        
        try:
            body = json.dumps(payload).encode('utf-8')
            headers = {'Content-Type': 'application/json'}
            req = urllib.request.Request(self.webhook_url, data=body, headers=headers, method='POST')
            
            with urllib.request.urlopen(req, timeout=30) as response:
                return json.loads(response.read().decode('utf-8'))
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def trigger_video_uploaded(self, video_data: dict) -> dict:
        """Trigger Zapier when a video is uploaded to YouTube."""
        return self._send_webhook('video_uploaded', video_data)
    
    def trigger_video_published(self, video_id: str, title: str, 
                               thumbnail_url: str = None) -> dict:
        """Trigger Zapier when a video is published."""
        return self._send_webhook('video_published', {
            'video_id': video_id,
            'title': title,
            'thumbnail_url': thumbnail_url,
            'published_at': datetime.now().isoformat()
        })
    
    def trigger_thumbnail_generated(self, video_id: str, 
                                    thumbnail_path: str) -> dict:
        """Trigger Zapier when a thumbnail is generated."""
        return self._send_webhook('thumbnail_generated', {
            'video_id': video_id,
            'thumbnail_path': thumbnail_path,
            'generated_at': datetime.now().isoformat()
        })
    
    def trigger_analytics_update(self, video_id: str, 
                                analytics_data: dict) -> dict:
        """Trigger Zapier with updated analytics data."""
        return self._send_webhook('analytics_updated', {
            'video_id': video_id,
            'analytics': analytics_data,
            'updated_at': datetime.now().isoformat()
        })
    
    def trigger_content_approved(self, content_id: int, 
                                 approval_status: str) -> dict:
        """Trigger Zapier when content is approved."""
        return self._send_webhook('content_approved', {
            'content_id': content_id,
            'status': approval_status,
            'approved_at': datetime.now().isoformat()
        })
    
    def action_update_crm_record(self, client_id: int, 
                                 update_data: dict) -> dict:
        """
        Update CRM record via Zapier workflow.
        
        Args:
            client_id: Client ID in the CRM
            update_data: Data to update
        
        Returns:
            Zapier action result
        """
        return self._send_webhook('crm_update', {
            'client_id': client_id,
            'update_data': update_data,
            'action': 'update_crm'
        })


def publish_video_to_youtube(video_id: str, title: str, description: str,
                             tags: List[str], thumbnail_path: str = None,
                             client_id: int = None, content_id: int = None,
                             use_zapier: bool = True) -> dict:
    """
    Publish or update a video on YouTube and record in database.
    
    Args:
        video_id: YouTube video ID (empty string for new upload)
        title: Video title
        description: Video description
        tags: List of YouTube tags
        thumbnail_path: Local path to thumbnail image
        client_id: Client ID for record linkage
        content_id: Content calendar ID
        use_zapier: Whether to trigger Zapier workflow
    
    Returns:
        Publication result dict
    """
    publisher = YouTubePublisher()
    zapier = ZapierYouTubeIntegration()
    
    result = {
        'video_id': video_id,
        'title': title,
        'published': False,
        'zapier_triggered': False
    }
    
    try:
        if video_id and video_id != 'new':
            # Update existing video
            publisher.update_video_description(video_id, description)
            
            if thumbnail_path:
                # Upload thumbnail
                publisher.set_video_thumbnail(video_id, f'file://{thumbnail_path}')
            
            result['published'] = True
            result['action'] = 'updated'
        else:
            # New video - would require YouTube Data API video insert
            # This typically requires OAuth with direct upload
            result['action'] = 'requires_direct_upload'
            result['instructions'] = 'Use YouTube Studio or API to upload video'
        
        # Save to database
        save_video_record(
            video_id=video_id or 'pending',
            title=title,
            description=description,
            tags=tags,
            thumbnail_url=thumbnail_path,
            status='published' if result['published'] else 'pending_upload',
            client_id=client_id,
            content_id=content_id
        )
        
        # Trigger Zapier workflow
        if use_zapier and result['published']:
            zapier.trigger_video_published(video_id, title, thumbnail_path)
            result['zapier_triggered'] = True
        
    except Exception as e:
        result['error'] = str(e)
    
    return result


def get_video_performance_summary(video_id: str = None, 
                                  days: int = 30) -> dict:
    """
    Get video performance summary.
    
    Args:
        video_id: Specific video ID, or None for channel overview
        days: Number of days of analytics
    
    Returns:
        Performance summary dict
    """
    publisher = YouTubePublisher()
    zapier = ZapierYouTubeIntegration()
    
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    if video_id:
        # Get specific video analytics
        try:
            analytics = publisher.get_video_analytics(video_id, start_date, end_date)
            
            # Trigger analytics update via Zapier
            zapier.trigger_analytics_update(video_id, analytics)
            
            return {
                'video_id': video_id,
                'period': f'{start_date} to {end_date}',
                'analytics': analytics,
                'zapier_notified': True
            }
        except Exception as e:
            return {'error': str(e), 'video_id': video_id}
    else:
        # Get channel overview
        try:
            channel_stats = publisher.get_channel_statistics()
            
            # Get local video records
            videos = get_published_videos(limit=50)
            
            return {
                'period': f'{start_date} to {end_date}',
                'channel': channel_stats,
                'local_videos': len(videos),
                'videos': videos
            }
        except Exception as e:
            return {'error': str(e)}


def sync_youtube_to_crm() -> dict:
    """
    Sync YouTube published videos to CRM content records.
    
    Returns:
        Sync result dict
    """
    zapier = ZapierYouTubeIntegration()
    
    try:
        videos = get_published_videos()
        sync_count = 0
        
        for video in videos:
            if video.get('client_id') and video.get('content_id'):
                # Update content calendar status
                conn = get_db_connection()
                cursor = conn.cursor()
                now = datetime.now().isoformat()
                
                cursor.execute('''
                    UPDATE content_calendar 
                    SET status = 'completed', updated_at = ?
                    WHERE id = ?
                ''', (now, video['content_id']))
                
                conn.commit()
                conn.close()
                
                # Trigger CRM update via Zapier
                zapier.action_update_crm_record(video['client_id'], {
                    'last_video_published': video.get('published_at'),
                    'total_videos': len(videos)
                })
                
                sync_count += 1
        
        return {
            'synced': sync_count,
            'total_videos': len(videos),
            'status': 'success'
        }
    except Exception as e:
        return {'error': str(e), 'status': 'failed'}


if __name__ == "__main__":
    print("First Page Strategy - YouTube Integration")
    print("=" * 40)
    
    # Check configuration
    print(f"\nYouTube API configured: {'Yes' if YOUTUBE_API_KEY else 'No'}")
    print(f"Zapier Webhook configured: {'Yes' if ZAPIER_WEBHOOK_URL else 'No'}")
    
    # Show published videos
    videos = get_published_videos(limit=5)
    print(f"\nPublished videos in database: {len(videos)}")
    
    for video in videos:
        print(f"  - {video['title']} ({video['video_id']})")
    
    # Test Zapier trigger (simulated if no webhook)
    zapier = ZapierYouTubeIntegration()
    test_trigger = zapier.trigger_video_published(
        video_id='test_video_123',
        title='Test Video'
    )
    print(f"\nZapier trigger test: {test_trigger.get('status', 'unknown')}")
