# First Page Strategy - Video Production Workflow

Complete documentation for the content-to-video pipeline system.

---

## Overview

This document describes the complete video production workflow for First Page Strategy, connecting AI-generated content to YouTube publishing with Zapier automation.

### Pipeline Flow

```
content_generator → video_pipeline → thumbnail_generator → YouTube upload → Zapier tracking
     (Step 1)           (Step 2)              (Step 3)              (Step 4)          (Step 5)
```

---

## Step 1: Content Generation

Content is created through the existing First Page Strategy pipeline system and stored in the `content_calendar` table.

### Content Types Supported
- Blog posts
- Social media posts
- **Video content** (primary focus)
- Newsletters
- Case studies
- Whitepapers

### Adding Video Content to Calendar

```python
from pipeline_system import add_content_item

# Add video content for a client
content_id = add_content_item(
    client_id=1,
    title="How to Build Thought Leadership",
    content_type="video",
    description="Learn the key strategies for establishing yourself as an authority in your industry through consistent, valuable content.",
    due_date="2026-04-15"
)
```

### Database Schema

```sql
-- content_calendar table
CREATE TABLE content_calendar (
    id INTEGER PRIMARY KEY,
    client_id INTEGER REFERENCES clients(id),
    title TEXT NOT NULL,
    content_type TEXT CHECK(content_type IN ('blog_post', 'social_media', 'video', ...)),
    description TEXT,
    due_date TEXT,
    status TEXT DEFAULT 'pending',
    created_at TEXT,
    updated_at TEXT
);
```

---

## Step 2: Video Pipeline Processing

The `video_pipeline.py` module converts content into video-ready materials.

### Usage

```python
from video_pipeline import (
    process_content_to_video,
    save_video_materials,
    batch_process_video_content,
    get_pending_video_content
)

# Process a single content item
materials = process_content_to_video(
    content_id=123,
    content_type='tips',       # 'tips', 'tutorial', 'thought_leadership', 'case_study'
    target_duration=5          # Target video length in minutes
)

# Save to files
output_path = save_video_materials(materials, output_format='both')

# View generated materials
print(f"Title: {materials['title']}")
print(f"Script: {materials['video_script']['script_text']}")
print(f"Description: {materials['youtube_description']}")
print(f"Tags: {materials['tags']}")
print(f"Thumbnail Prompt: {materials['thumbnail_prompt']}")
```

### Output Materials

| Material | Description |
|----------|-------------|
| `video_script` | Hook, main points, CTA, pacing notes |
| `youtube_description` | Formatted description with timestamps |
| `tags` | 15 YouTube-optimized tags |
| `thumbnail_prompt` | Image generation prompt for thumbnail |

### Batch Processing

```python
# Process all pending video content
results = batch_process_video_content(status='pending')

for result in results:
    print(f"{result['title']}: {result['status']}")
    if result['status'] == 'success':
        print(f"  Output: {result['output_dir']}")
```

---

## Step 3: Thumbnail Generation

The `thumbnail_generator.py` module creates YouTube thumbnails from titles.

### Usage

```python
from thumbnail_generator import (
    generate_thumbnail,
    generate_thumbnail_batch,
    generate_thumbnail_from_video_materials
)

# Simple thumbnail from title
path = generate_thumbnail(
    title="How to Dominate Search Results",
    subtitle="The complete content strategy guide",
    color_scheme='professional'  # 'professional', 'bold', 'minimal', 'modern', 'success'
)

# From video pipeline materials
path = generate_thumbnail_from_video_materials(materials)

# Batch generation
paths = generate_thumbnail_batch([
    {'title': 'Video 1', 'subtitle': 'Sub 1', 'color_scheme': 'professional'},
    {'title': 'Video 2', 'subtitle': 'Sub 2', 'color_scheme': 'bold'},
])
```

### Color Schemes

| Scheme | Background | Accent | Best For |
|--------|------------|--------|----------|
| `professional` | Deep Navy | Gold | Business, consulting |
| `bold` | Red | Yellow | Attention-grabbing |
| `minimal` | White | Navy | Clean, professional |
| `modern` | Dark Slate | Blue | Tech, modern |
| `success` | Green | Yellow | Results, growth |

### Output

- **Format**: JPEG (95% quality)
- **Size**: 1280x720 pixels (16:9 YouTube standard)
- **Location**: `~/first_page_strategy/video_output/thumbnails/`

---

## Step 4: YouTube Publishing

The `youtube_integration.py` module handles YouTube API operations and publishing.

### Configuration

Set these environment variables:

```bash
export YOUTUBE_API_KEY="your_api_key"
export YOUTUBE_CLIENT_ID="your_client_id"
export YOUTUBE_CLIENT_SECRET="your_client_secret"
export YOUTUBE_REFRESH_TOKEN="your_refresh_token"
export ZAPIER_WEBHOOK_URL="https://hooks.zapier.com/hooks/catch/xxx/"
```

### Getting YouTube API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable YouTube Data API v3 and YouTube Analytics API
4. Create OAuth 2.0 credentials (Web Application)
5. Get your Client ID, Client Secret
6. Generate a refresh token through the OAuth flow

### Publishing a Video

```python
from youtube_integration import (
    YouTubePublisher,
    publish_video_to_youtube,
    get_published_videos,
    get_video_performance_summary
)

# Initialize publisher
publisher = YouTubePublisher()

# Update video metadata (after manual upload)
result = publisher.update_video_description(
    video_id='dQw4w9WgXcQ',
    description='Updated video description...'
)

# Set thumbnail
publisher.set_video_thumbnail(
    video_id='dQw4w9WgXcQ',
    thumbnail_url='https://your-server.com/thumbnail.jpg'
)

# Or use the unified publish function
result = publish_video_to_youtube(
    video_id='dQw4w9WgXcQ',  # Use 'new' for new uploads
    title='How to Build Thought Leadership',
    description='Full YouTube description...',
    tags=['content marketing', 'thought leadership'],
    thumbnail_path='/path/to/thumbnail.jpg',
    client_id=1,
    content_id=123,
    use_zapier=True
)
```

### Getting Analytics

```python
# Get specific video analytics
analytics = get_video_performance_summary(video_id='dQw4w9WgXcQ', days=30)

# Get channel overview
overview = get_video_performance_summary(days=7)
```

---

## Step 5: Zapier Automation

The `ZapierYouTubeIntegration` class provides workflow triggers.

### Available Triggers

| Trigger | When |
|---------|------|
| `trigger_video_uploaded` | Video successfully uploaded to YouTube |
| `trigger_video_published` | Video metadata updated and live |
| `trigger_thumbnail_generated` | Thumbnail image created |
| `trigger_analytics_update` | New analytics data available |
| `trigger_content_approved` | Content approved for publishing |

### Example Zapier Workflows

#### Workflow 1: Content Approval Notification
```
Trigger: Zapier catches webhook
  → Content approved via CMS
Action: Send Slack notification to marketing team
Action: Update Google Sheets with video status
```

#### Workflow 2: Analytics Weekly Report
```
Trigger: Schedule (every Monday)
Action: Call YouTube integration to fetch videos
Action: Compile analytics in Google Sheets
Action: Send email summary
```

#### Workflow 3: Auto-Publish to Social
```
Trigger: YouTube video published
Action: Create social media posts (Buffer/Hootsuite)
Action: Post LinkedIn update with video link
Action: Add to email newsletter draft
```

### Using Zapier Webhooks

```python
from youtube_integration import ZapierYouTubeIntegration

zapier = ZapierYouTubeIntegration(webhook_url='your_webhook_url')

# Trigger when video is published
zapier.trigger_video_published(
    video_id='abc123',
    title='My Video Title',
    thumbnail_url='https://...'
)

# Update CRM when analytics are ready
zapier.trigger_analytics_update(
    video_id='abc123',
    analytics_data={'views': 1000, 'likes': 50}
)
```

---

## Complete Workflow Example

```python
#!/usr/bin/env python3
"""
Complete video production workflow example
"""

from video_pipeline import (
    process_content_to_video,
    save_video_materials,
    batch_process_video_content
)
from thumbnail_generator import generate_thumbnail_from_video_materials
from youtube_integration import (
    publish_video_to_youtube,
    ZapierYouTubeIntegration,
    sync_youtube_to_crm
)

def main():
    print("Starting video production workflow...")
    
    # Step 1: Process all pending video content
    print("\n[1/5] Processing video content...")
    results = batch_process_video_content(status='pending')
    print(f"    Processed {len(results)} items")
    
    # Step 2: Generate thumbnails for each
    print("\n[2/5] Generating thumbnails...")
    for result in results:
        if result['status'] == 'success':
            # Load saved materials
            from video_pipeline import OUTPUT_DIR
            import json
            
            materials_path = OUTPUT_DIR / f"video_{result['content_id']}"
            # In production, load from saved JSON
            
            # Generate thumbnail
            # thumbnail_path = generate_thumbnail_from_video_materials(materials)
            print(f"    Thumbnail ready for: {result['title']}")
    
    # Step 3: Manual upload to YouTube Studio
    print("\n[3/5] Manual upload to YouTube Studio")
    print("    Upload video file and thumbnail")
    print("    Copy the video ID returned by YouTube")
    
    # Step 4: Update metadata via API
    print("\n[4/5] Updating YouTube metadata...")
    video_id = input("Enter YouTube video ID: ")
    
    for result in results:
        if result['status'] == 'success':
            # In production, load actual materials
            publish_video_to_youtube(
                video_id=video_id,
                title=f"NEW TITLE",
                description="Updated description",
                tags=['tag1', 'tag2'],
                thumbnail_path='/path/to/thumb.jpg',
                use_zapier=True
            )
    
    # Step 5: Sync to CRM and trigger workflows
    print("\n[5/5] Syncing to CRM...")
    sync_result = sync_youtube_to_crm()
    print(f"    Synced {sync_result.get('synced', 0)} videos")
    
    print("\n✓ Workflow complete!")

if __name__ == "__main__":
    main()
```

---

## File Structure

```
~/first_page_strategy/
├── pipeline_system.py          # CRM and content calendar
├── video_pipeline.py            # Content → video script/conversion
├── thumbnail_generator.py        # Create thumbnail images
├── youtube_integration.py       # YouTube API + Zapier triggers
├── workflow.md                   # This documentation
├── video_output/                # Generated materials
│   ├── video_123/               # Per-content folder
│   │   ├── materials.json
│   │   └── script.txt
│   └── thumbnails/
│       └── thumb_*.jpg
└── pipeline.db                  # SQLite database
```

---

## Database Tables

### youtube_videos
```sql
CREATE TABLE youtube_videos (
    id INTEGER PRIMARY KEY,
    video_id TEXT UNIQUE,
    title TEXT,
    description TEXT,
    tags TEXT,
    thumbnail_url TEXT,
    status TEXT DEFAULT 'uploaded',
    client_id INTEGER,
    content_id INTEGER,
    published_at TEXT,
    created_at TEXT,
    updated_at TEXT
);
```

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| YouTube API quota exceeded | Reduce API calls, batch requests |
| Thumbnail fonts missing | System will use default font |
| Zapier webhook fails | Check URL, retry logic in code |
| Content not processing | Check content_type='video' in database |

### API Rate Limits

- YouTube Data API: 10,000 units/day (default)
- YouTube Analytics API: 10,000 requests/day
- Refresh token valid for 6 months

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Now all API calls will print detailed logs
```

---

## Support

For issues or questions about this workflow, contact the First Page Strategy technical team.

---

**Version**: 1.0  
**Last Updated**: April 2026  
**Maintained by**: First Page Strategy Dev Team
