"""
First Page Strategy - Video Pipeline
Converts AI-generated content into video scripts, descriptions, tags, and thumbnail prompts.
Integrates with the existing content_calendar in pipeline_system.py.
"""

import sqlite3
import json
import re
from datetime import datetime
from pathlib import Path

DATABASE = Path.home() / 'first_page_strategy' / 'pipeline.db'
OUTPUT_DIR = Path.home() / 'first_page_strategy' / 'video_output'
OUTPUT_DIR.mkdir(exist_ok=True)


def get_db_connection():
    """Get database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def get_video_content_items(status='completed'):
    """Fetch video content items from the content calendar."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT cc.*, c.company as client_company, c.first_name || ' ' || c.last_name as client_name
        FROM content_calendar cc
        JOIN clients c ON cc.client_id = c.id
        WHERE cc.content_type = 'video' AND cc.status = ?
        ORDER BY cc.due_date DESC
    ''', (status,))
    items = cursor.fetchall()
    conn.close()
    return items


def get_pending_video_content():
    """Get all pending/in-progress video content."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT cc.*, c.company as client_company, c.first_name || ' ' || c.last_name as client_name
        FROM content_calendar cc
        JOIN clients c ON cc.client_id = c.id
        WHERE cc.content_type = 'video' AND cc.status IN ('pending', 'in_progress')
        ORDER BY cc.due_date ASC
    ''')
    items = cursor.fetchall()
    conn.close()
    return items


def generate_video_script(title, description, content_type='tips', target_duration_minutes=5):
    """
    Generate a video script from content title and description.
    
    Args:
        title: The video title
        description: The source content/description
        content_type: Type of video (tips, tutorial, thought_leadership, case_study)
        target_duration_minutes: Target video length
    
    Returns:
        Dictionary with script sections
    """
    # Estimate words based on duration (150 words per minute for speaking)
    target_words = target_duration_minutes * 150
    
    # Clean and structure the description
    clean_description = clean_text(description)
    
    # Generate hook (first 30 seconds)
    hook = generate_hook(title, clean_description, content_type)
    
    # Generate main content outline
    main_points = extract_main_points(clean_description, max_points=5)
    
    # Generate call to action
    cta = generate_cta(content_type, target_duration_minutes)
    
    # Estimate actual duration based on generated content
    estimated_words = len(hook.split()) + sum(len(p.split()) for p in main_points) + len(cta.split())
    estimated_duration = max(1, estimated_words // 150)
    
    return {
        'title': title,
        'hook': hook,
        'main_points': main_points,
        'call_to_action': cta,
        'estimated_duration_minutes': estimated_duration,
        'script_text': f"{hook}\n\n" + "\n\n".join(f"Point {i+1}: {p}" for i, p in enumerate(main_points)) + f"\n\n{cta}",
        ' pacing_notes': generate_pacing_notes(estimated_duration, content_type)
    }


def clean_text(text):
    """Clean and format text for video script."""
    if not text:
        return ""
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Capitalize first letter of sentences
    sentences = text.split('. ')
    text = '. '.join(s.strip().capitalize() for s in sentences if s.strip())
    return text.strip()


def generate_hook(title, description, content_type):
    """Generate an engaging opening hook for the video."""
    hooks = {
        'tips': [
            "In this video, I'm going to share {count} {type} that will transform your {topic}. "
            "If you're serious about {topic}, you need to watch until the end.",
            "What if I told you that {description[:100]}... Most people get this completely wrong. "
            "Today, I'm going to show you exactly how to {topic} the right way."
        ],
        'tutorial': [
            "By the end of this video, you'll know exactly how to {topic}. "
            "I'll walk you through each step, starting right now.",
            "Learning to {topic} is easier than you think. In the next few minutes, "
            "I'll give you the exact process I use with my clients."
        ],
        'thought_leadership': [
            "There's a fundamental misunderstanding about {topic} that I need to address. "
            "After working with hundreds of clients, here's what I've learned.",
            "I want to challenge your thinking about {topic}. What if everything you believed was incomplete? "
            "Let me explain."
        ],
        'case_study': [
            "This client's results speak for themselves: {description[:80]}... "
            "In this video, I'll break down exactly how we achieved this.",
            "When I first started working with this client, they were struggling with {topic}. "
            "Six months later? Here's what changed."
        ]
    }
    
    topic = extract_topic(title)
    hook_template = hooks.get(content_type, hooks['tips'])[0]
    
    # Generate a relevant question based on title
    question = generate_hook_question(title)
    
    hook = f"{question}\n\n"
    hook += hook_template.format(
        count=3,
        type='strategies' if content_type != 'tutorial' else 'steps',
        topic=topic,
        description=description[:100] if description else topic
    )
    
    return hook


def extract_topic(title):
    """Extract the main topic from a title."""
    # Remove common filler words
    fillers = ['how to', 'why', 'what is', 'the', 'a', 'an', 'in', 'for', 'your', 'my']
    topic = title.lower()
    for filler in fillers:
        topic = topic.replace(filler, '')
    topic = re.sub(r'[^\w\s]', '', topic)
    return topic.strip()[:50]


def generate_hook_question(title):
    """Generate an engaging question from the title."""
    topic = extract_topic(title)
    questions = [
        f"Have you ever wondered how to master {topic}?",
        f"What if you could {topic} in half the time?",
        f"Ready to learn the secrets of {topic}?",
        f"Want to know why most people fail at {topic}?",
    ]
    import random
    return random.choice(questions)


def extract_main_points(text, max_points=5):
    """Extract main points from text content."""
    if not text:
        return [f"Point 1: Start with the fundamentals", f"Point 2: Build on your foundation"]
    
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    
    # If we have enough sentences, use them as points
    if len(sentences) >= max_points:
        # Select distributed points
        step = len(sentences) // max_points
        selected = [sentences[i * step] for i in range(max_points)]
    else:
        selected = sentences[:max_points] if sentences else []
        # Pad with generated points if needed
        while len(selected) < max_points:
            selected.append(f"Key insight about {extract_topic(text or 'your topic')}")
    
    # Clean and format each point
    formatted_points = []
    for i, point in enumerate(selected[:max_points]):
        # Ensure point is a complete thought
        if not point.endswith('.'):
            point += '.'
        formatted_points.append(f"Point {i+1}: {point}")
    
    return formatted_points


def generate_cta(content_type, duration):
    """Generate an appropriate call to action based on video type."""
    ctas = {
        'tips': [
            "If you found this valuable, smash that like button and subscribe for more content like this. "
            "Drop a comment below with your biggest takeaway!",
            "What strategy are you going to implement first? Let me know in the comments!"
        ],
        'tutorial': [
            "Now it's your turn. Start implementing these steps today and let me know how it goes. "
            "Subscribe for more tutorials.",
            "Try this process and share your results with me in the comments below."
        ],
        'thought_leadership': [
            "I'd love to hear your perspective on this. Agree? Disagree? Let me know in the comments. "
            "And subscribe if you want more insights like this.",
            "If this made you think differently, share it with someone who needs to hear it."
        ],
        'case_study': [
            "Want to achieve similar results? Check the description for how to connect with me. "
            "Subscribe and I'll show you more success stories.",
            "Ready to write your own success story? Let's talk about your goals."
        ]
    }
    
    import random
    return random.choice(ctas.get(content_type, ctas['tips']))


def generate_pacing_notes(duration, content_type):
    """Generate pacing guidance for video production."""
    notes = {
        'tips': f"- Hook: 0:00-0:30 (30 seconds)\n- Main content: 0:30-{duration-1}:00 ({duration-1} minutes)\n- CTA: {duration-1}:00-{duration}:00 (30 seconds)",
        'tutorial': f"- Introduction: 0:00-0:45 (45 seconds)\n- Step-by-step: 0:45-{duration-1}:00 ({duration-2} minutes)\n- Summary & CTA: {duration-1}:00-{duration}:00 (1 minute)",
        'thought_leadership': f"- Hook & context: 0:00-1:00 (1 minute)\n- Core insight: 1:00-{duration-1}:00 ({duration-2} minutes)\n- CTA: {duration-1}:00-{duration}:00 (1 minute)",
        'case_study': f"- Hook (teaser): 0:00-0:30 (30 seconds)\n- The challenge: 0:30-1:30 (1 minute)\n- The solution: 1:30-{duration-2}:00 ({duration-3} minutes)\n- Results & CTA: {duration-2}:00-{duration}:00 (2 minutes)"
    }
    return notes.get(content_type, notes['tips'])


def generate_youtube_description(title, script_data, client_name=None, include_timestamps=True):
    """
    Generate a complete YouTube video description.
    
    Args:
        title: Video title
        script_data: Output from generate_video_script
        client_name: Optional client name for attribution
        include_timestamps: Whether to include video timestamps
    
    Returns:
        Complete YouTube description string
    """
    description_parts = []
    
    # Title line
    description_parts.append(f"📌 {title}")
    description_parts.append("")
    
    # Hook/summary
    description_parts.append("In this video, you'll learn:")
    for point in script_data['main_points'][:3]:
        clean_point = point.replace('Point ', '✅ ')
        description_parts.append(clean_point)
    description_parts.append("")
    
    # Timestamps (if requested)
    if include_timestamps:
        description_parts.append("⏱️ TIMESTAMPS:")
        duration = script_data['estimated_duration_minutes']
        description_parts.append(f"0:00 - Introduction & Hook")
        if duration > 1:
            description_parts.append(f"0:30 - Main Content")
        if duration > 3:
            description_parts.append(f"{duration-1}:00 - Conclusion & CTA")
        else:
            description_parts.append(f"{duration}:00 - Like, Subscribe & Comment")
        description_parts.append("")
    
    # About section
    description_parts.append("📝 ABOUT THIS VIDEO:")
    description_parts.append(f"Duration: ~{script_data['estimated_duration_minutes']} minutes")
    if client_name:
        description_parts.append(f"Client: {client_name}")
    description_parts.append("")
    
    # Call to action
    description_parts.append("💬 Let's Connect!")
    description_parts.append("What's your biggest takeaway? Comment below!")
    description_parts.append("")
    
    # Standard hashtags
    description_parts.append("#FirstPageStrategy #ContentMarketing #ThoughtLeadership")
    
    return "\n".join(description_parts)


def generate_tags(title, description, max_tags=15):
    """
    Generate YouTube tags from title and description.
    
    Args:
        title: Video title
        description: Video description
        max_tags: Maximum number of tags to return
    
    Returns:
        List of tags
    """
    import random
    
    # Base tags for First Page Strategy
    base_tags = [
        'First Page Strategy', 'content marketing', 'SEO', 'digital marketing',
        'personal branding', 'thought leadership', 'LinkedIn marketing',
        'content creation', 'marketing tips', 'business strategy'
    ]
    
    # Extract keywords from title
    title_words = re.findall(r'\b[a-z]{4,}\b', title.lower())
    title_tags = [word for word in title_words if word not in 
                  ['from', 'with', 'that', 'this', 'your', 'have', 'more', 'than', 'about']]
    
    # Extract keywords from description
    desc_words = re.findall(r'\b[a-z]{4,}\b', description.lower())
    desc_tags = list(set([w for w in desc_words if w not in 
                         ['from', 'with', 'that', 'this', 'your', 'have', 'more', 'than', 'about',
                          'will', 'were', 'been', 'being', 'would', 'could', 'should', 'they', 'their']]))
    
    # Combine and deduplicate
    all_tags = list(set(title_tags + desc_tags))[:max_tags-3]  # Reserve 3 for base tags
    
    # Add some variety and base tags
    final_tags = base_tags[:3] + all_tags
    
    # Add content-type specific tags
    if any(w in title.lower() + description.lower() for w in ['how', 'tutorial', 'step']):
        final_tags.append('how to')
    if any(w in title.lower() + description.lower() for w in ['tips', 'advice', 'strategy']):
        final_tags.append('marketing tips')
    if any(w in title.lower() + description.lower() for w in ['linkedin', 'social media']):
        final_tags.append('LinkedIn growth')
    
    return list(set(final_tags))[:max_tags]


def generate_thumbnail_prompt(title, style='professional'):
    """
    Generate an image generation prompt for video thumbnail.
    
    Args:
        title: Video title
        style: Thumbnail style (professional, bold, minimal)
    
    Returns:
        Image generation prompt string
    """
    topic = extract_topic(title)
    
    prompts = {
        'professional': (
            f"YouTube thumbnail for video titled '{title}'. "
            f"Clean, professional design with bold text overlay featuring key words from title. "
            f"Modern business aesthetic, blue and gold color scheme, "
            f"high contrast for visibility at small sizes. "
            f"Expressive human face showing engagement, "
            f"bright lighting, HD quality, 16:9 aspect ratio."
        ),
        'bold': (
            f"YouTube thumbnail: '{title}'. "
            f"High impact design with LARGE BOLD TEXT on image. "
            f"Eye-catching colors (red, yellow, black), "
            f"dynamic composition, slight motion blur, "
            f"attention-grabbing graphics, "
            f"professional lighting, ultra HD, 16:9 aspect ratio."
        ),
        'minimal': (
            f"YouTube thumbnail for '{title}'. "
            f"Minimalist design, clean white background with subtle accent color. "
            f"Elegant typography, single focal point, "
            f"professional business style, "
            f"subtle shadow effects, "
            f"crisp and modern look, 16:9 aspect ratio."
        )
    }
    
    return prompts.get(style, prompts['professional'])


def process_content_to_video(content_id, content_type='tips', target_duration=5):
    """
    Process a content calendar item into video-ready materials.
    
    Args:
        content_id: ID from content_calendar table
        content_type: Type of video to create
        target_duration: Target video duration in minutes
    
    Returns:
        Dictionary with all video materials
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT cc.*, c.company as client_company, c.first_name || ' ' || c.last_name as client_name
        FROM content_calendar cc
        JOIN clients c ON cc.client_id = c.id
        WHERE cc.id = ?
    ''', (content_id,))
    content = cursor.fetchone()
    conn.close()
    
    if not content:
        return {'error': f'Content item {content_id} not found'}
    
    # Generate video materials
    script_data = generate_video_script(
        title=content['title'],
        description=content['description'] or '',
        content_type=content_type,
        target_duration_minutes=target_duration
    )
    
    description = generate_youtube_description(
        title=content['title'],
        script_data=script_data,
        client_name=content['client_name']
    )
    
    tags = generate_tags(
        title=content['title'],
        description=content['description'] or ''
    )
    
    thumbnail_prompt = generate_thumbnail_prompt(content['title'])
    
    # Compile all materials
    video_materials = {
        'content_id': content_id,
        'title': content['title'],
        'client': content['client_name'],
        'video_script': script_data,
        'youtube_description': description,
        'tags': tags,
        'thumbnail_prompt': thumbnail_prompt,
        'metadata': {
            'content_type': content_type,
            'target_duration_minutes': target_duration,
            'generated_at': datetime.now().isoformat(),
            'source_content_type': content['content_type'],
            'source_description': content['description']
        }
    }
    
    return video_materials


def save_video_materials(video_materials, output_format='json'):
    """
        Save video materials to file.
        
        Args:
            video_materials: Output from process_content_to_video
            output_format: Format to save ('json', 'txt', or 'both')
        """
    output_dir = OUTPUT_DIR / f"video_{video_materials['content_id']}"
    output_dir.mkdir(exist_ok=True)
    
    base_name = sanitize_filename(video_materials['title'][:50])
    
    if output_format in ('json', 'both'):
        json_path = output_dir / f"{base_name}_materials.json"
        with open(json_path, 'w') as f:
            json.dump(video_materials, f, indent=2, default=str)
    
    if output_format in ('txt', 'both'):
        txt_path = output_dir / f"{base_name}_script.txt"
        with open(txt_path, 'w') as f:
            f.write(f"=" * 60 + "\n")
            f.write(f"VIDEO SCRIPT: {video_materials['title']}\n")
            f.write(f"=" * 60 + "\n\n")
            f.write(f"CLIENT: {video_materials['client']}\n")
            f.write(f"DURATION: ~{video_materials['video_script']['estimated_duration_minutes']} minutes\n")
            f.write(f"GENERATED: {video_materials['metadata']['generated_at']}\n\n")
            
            f.write("-" * 60 + "\n")
            f.write("SCRIPT\n")
            f.write("-" * 60 + "\n\n")
            f.write(video_materials['video_script']['script_text'])
            f.write("\n\n")
            
            f.write("-" * 60 + "\n")
            f.write("PACING NOTES\n")
            f.write("-" * 60 + "\n\n")
            f.write(video_materials['video_script']['pacing_notes'])
            f.write("\n\n")
            
            f.write("-" * 60 + "\n")
            f.write("YOUTUBE DESCRIPTION\n")
            f.write("-" * 60 + "\n\n")
            f.write(video_materials['youtube_description'])
            f.write("\n\n")
            
            f.write("-" * 60 + "\n")
            f.write("TAGS\n")
            f.write("-" * 60 + "\n\n")
            f.write(", ".join(video_materials['tags']))
            f.write("\n\n")
            
            f.write("-" * 60 + "\n")
            f.write("THUMBNAIL PROMPT\n")
            f.write("-" * 60 + "\n\n")
            f.write(video_materials['thumbnail_prompt'])
    
    return str(output_dir)


def sanitize_filename(filename):
    """Remove invalid characters from filename."""
    filename = re.sub(r'[^\w\s-]', '', filename)
    filename = re.sub(r'[\s]+', '_', filename)
    return filename[:50]


def batch_process_video_content(content_ids=None, status='completed'):
    """
    Process multiple content items into video materials.
    
    Args:
        content_ids: Specific IDs to process, or None for all matching items
        status: Content status to filter by
    
    Returns:
        List of processed video materials
    """
    if content_ids:
        conn = get_db_connection()
        cursor = conn.cursor()
        placeholders = ','.join('?' * len(content_ids))
        cursor.execute(f'''
            SELECT cc.*, c.company as client_company, c.first_name || ' ' || c.last_name as client_name
            FROM content_calendar cc
            JOIN clients c ON cc.client_id = c.id
            WHERE cc.id IN ({placeholders}) AND cc.content_type = 'video'
        ''', content_ids)
        items = cursor.fetchall()
        conn.close()
    else:
        items = get_video_content_items(status=status)
    
    results = []
    for item in items:
        try:
            materials = process_content_to_video(item['id'])
            if 'error' not in materials:
                save_video_materials(materials)
                results.append({
                    'content_id': item['id'],
                    'title': item['title'],
                    'status': 'success',
                    'output_dir': str(OUTPUT_DIR / f"video_{item['id']}")
                })
            else:
                results.append({
                    'content_id': item['id'],
                    'title': item['title'],
                    'status': 'error',
                    'error': materials['error']
                })
        except Exception as e:
            results.append({
                'content_id': item['id'],
                'title': item['title'],
                'status': 'error',
                'error': str(e)
            })
    
    return results


if __name__ == "__main__":
    # Example usage
    print("First Page Strategy - Video Pipeline")
    print("=" * 40)
    
    # Get pending video content
    pending = get_pending_video_content()
    print(f"\nFound {len(pending)} pending video content items")
    
    # Process first pending item as demo
    if pending:
        demo_content_id = pending[0]['id']
        print(f"\nProcessing demo for content ID: {demo_content_id}")
        
        materials = process_content_to_video(demo_content_id, content_type='tips', target_duration=3)
        
        print(f"\nTitle: {materials['title']}")
        print(f"Estimated Duration: {materials['video_script']['estimated_duration_minutes']} minutes")
        print(f"\nTags ({len(materials['tags'])}): {', '.join(materials['tags'][:5])}...")
        print(f"\nThumbnail Prompt Preview:\n{materials['thumbnail_prompt'][:200]}...")
        
        # Save materials
        output_path = save_video_materials(materials)
        print(f"\nMaterials saved to: {output_path}")
