"""
First Page Strategy - Thumbnail Generator
Creates YouTube thumbnail images from video titles using PIL/Pillow.
Generates professional, eye-catching thumbnails optimized for YouTube.
"""

import os
import textwrap
from pathlib import Path
from typing import Tuple, Optional, List

# Try to import PIL, install if needed
try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    import subprocess
    subprocess.check_call(['pip', 'install', 'Pillow'])
    from PIL import Image, ImageDraw, ImageFont, ImageFilter


# Configuration
THUMBNAIL_WIDTH = 1280
THUMBNAIL_HEIGHT = 720
THUMBNAIL_DIR = Path.home() / 'first_page_strategy' / 'video_output' / 'thumbnails'
THUMBNAIL_DIR.mkdir(parents=True, exist_ok=True)

# Color schemes (YouTube-friendly)
COLOR_SCHEMES = {
    'professional': {
        'background': (26, 54, 93),      # Deep Navy
        'accent': (214, 158, 46),         # Gold/Amber
        'text': (255, 255, 255),          # White
        'text_shadow': (0, 0, 0),         # Black shadow
        'gradient_start': (26, 54, 93),
        'gradient_end': (45, 90, 150)
    },
    'bold': {
        'background': (220, 38, 38),       # Red
        'accent': (251, 191, 36),         # Yellow
        'text': (255, 255, 255),           # White
        'text_shadow': (0, 0, 0),          # Black shadow
        'gradient_start': (185, 28, 28),
        'gradient_end': (220, 38, 38)
    },
    'minimal': {
        'background': (255, 255, 255),     # White
        'accent': (26, 54, 93),            # Navy
        'text': (45, 55, 72),              # Charcoal
        'text_shadow': (200, 200, 200),    # Light gray
        'gradient_start': (240, 240, 240),
        'gradient_end': (255, 255, 255)
    },
    'modern': {
        'background': (15, 23, 42),        # Dark slate
        'accent': (59, 130, 246),          # Blue
        'text': (255, 255, 255),           # White
        'text_shadow': (0, 0, 0),          # Black shadow
        'gradient_start': (15, 23, 42),
        'gradient_end': (30, 41, 75)
    },
    'success': {
        'background': (22, 163, 74),       # Green
        'accent': (253, 224, 71),          # Yellow
        'text': (255, 255, 255),           # White
        'text_shadow': (0, 0, 0),          # Black shadow
        'gradient_start': (22, 163, 74),
        'gradient_end': (34, 197, 94)
    }
}

# Font configurations
FONT_SIZES = {
    'title': 72,
    'subtitle': 48,
    'tag': 36
}

# Try to find system fonts, fall back to default
def get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Get a font of the specified size."""
    font_paths = []
    
    if bold:
        font_paths = [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
            '/System/Library/Fonts/Helvetica.ttc',
            'C:/Windows/Fonts/arialbd.ttf',
            '/Library/Fonts/Arial Bold.ttf'
        ]
    else:
        font_paths = [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSans.ttf',
            '/System/Library/Fonts/Helvetica.ttc',
            'C:/Windows/Fonts/arial.ttf',
            '/Library/Fonts/Arial.ttf'
        ]
    
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except:
                continue
    
    # Return default if no fonts found
    return ImageFont.load_default()


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """Convert RGB tuple to hex color."""
    return '#{:02x}{:02x}{:02x}'.format(*rgb)


def create_gradient_background(width: int, height: int,
                                start_color: Tuple[int, int, int],
                                end_color: Tuple[int, int, int],
                                direction: str = 'vertical') -> Image.Image:
    """Create a gradient background image."""
    base = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(base)
    
    for i in range(height if direction == 'vertical' else width):
        if direction == 'vertical':
            ratio = i / height
            color = tuple(int(start + (end - start) * ratio) 
                         for start, end in zip(start_color, end_color))
            draw.line([(0, i), (width, i)], fill=color)
        else:
            ratio = i / width
            color = tuple(int(start + (end - start) * ratio) 
                         for start, end in zip(start_color, end_color))
            draw.line([(i, 0), (i, height)], fill=color)
    
    return base


def add_text_with_outline(draw: ImageDraw.Draw, position: Tuple[int, int],
                          text: str, font: ImageFont.FreeTypeFont,
                          text_color: Tuple[int, int, int],
                          outline_color: Tuple[int, int, int],
                          outline_width: int = 2) -> Tuple[int, int]:
    """Draw text with outline/shadow effect."""
    x, y = position
    
    # Draw outline by shifting text in all directions
    for dx in range(-outline_width, outline_width + 1, max(1, outline_width // 2)):
        for dy in range(-outline_width, outline_width + 1, max(1, outline_width // 2)):
            if dx != 0 or dy != 0:
                draw.text((x + dx, y + dy), text, font=font, fill=outline_color)
    
    # Draw main text
    draw.text((x, y), text, font=font, fill=text_color)
    
    # Get text bounding box for return
    bbox = draw.textbbox((x, y), text, font=font)
    return (bbox[2] - bbox[0], bbox[3] - bbox[1])


def add_graphic_element(draw: ImageDraw.Draw, width: int, height: int,
                       accent_color: Tuple[int, int, int],
                       element_type: str = 'corner') -> None:
    """Add decorative graphic elements to the thumbnail."""
    if element_type == 'corner':
        # Top-left corner accent
        draw.polygon([(0, 0), (100, 0), (0, 100)], fill=accent_color)
        # Bottom-right corner accent
        draw.polygon([(width, height), (width - 100, height), (width, height - 100)], 
                    fill=accent_color)
    elif element_type == 'border':
        # Thin border
        draw.rectangle([5, 5, width - 5, height - 5], outline=accent_color, width=3)
    elif element_type == 'line':
        # Horizontal line accent
        draw.line([(50, height // 2 - 2), (width - 50, height // 2 - 2)], 
                 fill=accent_color, width=4)


def generate_thumbnail(title: str, subtitle: str = None,
                       tagline: str = None,
                       color_scheme: str = 'professional',
                       style: str = 'standard',
                       output_filename: str = None) -> str:
    """
    Generate a YouTube thumbnail from a title and optional subtitle.
    
    Args:
        title: Main title text (keep under 40 characters for best results)
        subtitle: Optional subtitle or topic line
        tagline: Optional tagline or call-to-action
        color_scheme: Color scheme name ('professional', 'bold', 'minimal', 'modern', 'success')
        style: Thumbnail style ('standard', 'bold_text', 'minimal', 'split')
        output_filename: Custom output filename (without extension)
    
    Returns:
        Path to generated thumbnail image
    """
    # Get color scheme
    scheme = COLOR_SCHEMES.get(color_scheme, COLOR_SCHEMES['professional'])
    
    # Create gradient background
    background = create_gradient_background(
        THUMBNAIL_WIDTH, THUMBNAIL_HEIGHT,
        scheme['gradient_start'],
        scheme['gradient_end'],
        'vertical'
    )
    
    # Convert to RGBA for effects
    background = background.convert('RGBA')
    
    # Add subtle texture/blur effect
    background_raw = background.copy()
    background_raw = background_raw.filter(ImageFilter.GaussianBlur(radius=0))
    
    # Create drawable image
    img = background.copy()
    draw = ImageDraw.Draw(img)
    
    # Add graphic elements based on style
    if style == 'standard':
        add_graphic_element(draw, THUMBNAIL_WIDTH, THUMBNAIL_HEIGHT, 
                           scheme['accent'], 'corner')
    elif style == 'bold_text':
        add_graphic_element(draw, THUMBNAIL_WIDTH, THUMBNAIL_HEIGHT,
                           scheme['accent'], 'border')
    
    # Prepare text elements
    title_lines = wrap_title(title, max_chars=35)
    
    # Get fonts
    title_font = get_font(FONT_SIZES['title'], bold=True)
    subtitle_font = get_font(FONT_SIZES['subtitle'], bold=False)
    tagline_font = get_font(FONT_SIZES['tag'], bold=False)
    
    # Calculate text positions
    center_x = THUMBNAIL_WIDTH // 2
    content_top = THUMBNAIL_HEIGHT // 3
    
    # Draw title
    if len(title_lines) == 1:
        text_width = draw.textlength(title_lines[0], font=title_font)
        x_pos = center_x - text_width // 2
        add_text_with_outline(draw, (x_pos, content_top),
                             title_lines[0], title_font,
                             scheme['text'], scheme['text_shadow'], 3)
        title_bottom = content_top + FONT_SIZES['title']
    else:
        title_bottom = content_top
        for i, line in enumerate(title_lines):
            text_width = draw.textlength(line, font=title_font)
            x_pos = center_x - text_width // 2
            y_pos = content_top + (i * (FONT_SIZES['title'] + 10))
            add_text_with_outline(draw, (x_pos, y_pos),
                                 line, title_font,
                                 scheme['text'], scheme['text_shadow'], 3)
        title_bottom = content_top + (len(title_lines) * (FONT_SIZES['title'] + 10))
    
    # Draw subtitle if provided
    subtitle_top = title_bottom + 30
    if subtitle:
        subtitle_lines = wrap_title(subtitle, max_chars=50)
        for i, line in enumerate(subtitle_lines[:2]):  # Max 2 lines
            text_width = draw.textlength(line, font=subtitle_font)
            x_pos = center_x - text_width // 2
            y_pos = subtitle_top + (i * (FONT_SIZES['subtitle'] + 5))
            add_text_with_outline(draw, (x_pos, y_pos),
                                 line, subtitle_font,
                                 scheme['accent'], scheme['text_shadow'], 2)
        subtitle_bottom = subtitle_top + (len(subtitle_lines) * (FONT_SIZES['subtitle']))
    else:
        subtitle_bottom = subtitle_top
    
    # Draw tagline at bottom
    if tagline:
        tagline_y = THUMBNAIL_HEIGHT - 80
        text_width = draw.textlength(tagline, font=tagline_font)
        x_pos = center_x - text_width // 2
        add_text_with_outline(draw, (x_pos, tagline_y),
                             tagline, tagline_font,
                             scheme['text'], scheme['text_shadow'], 1)
    
    # Add "FPS" brand watermark
    fps_font = get_font(24, bold=True)
    draw.text((20, THUMBNAIL_HEIGHT - 40), "First Page Strategy", 
             font=fps_font, fill=(*scheme['accent'], 180))
    
    # Convert back to RGB for JPEG saving
    final_img = img.convert('RGB')
    
    # Generate output filename
    if not output_filename:
        safe_title = ''.join(c if c.isalnum() or c in ' -_' else '_' for c in title)
        safe_title = safe_title[:50].strip()
        output_filename = f"thumb_{safe_title}_{color_scheme}"
    
    output_path = THUMBNAIL_DIR / f"{output_filename}.jpg"
    
    # Save thumbnail
    final_img.save(output_path, 'JPEG', quality=95, optimize=True)
    
    return str(output_path)


def wrap_title(title: str, max_chars: int = 35) -> List[str]:
    """Wrap title text into multiple lines."""
    if len(title) <= max_chars:
        return [title]
    
    # Try to break at word boundaries
    words = title.split()
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        word_length = len(word)
        if current_length + word_length + len(current_line) <= max_chars:
            current_line.append(word)
            current_length += word_length
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
            current_length = word_length
    
    if current_line:
        lines.append(' '.join(current_line))
    
    # If still too long, force wrap
    if len(lines) == 1 and len(title) > max_chars:
        lines = textwrap.wrap(title, max_chars)
    
    return lines[:3]  # Max 3 lines


def generate_thumbnail_batch(titles: List[dict], 
                             color_scheme: str = 'professional') -> List[str]:
    """
    Generate multiple thumbnails from a list of title configs.
    
    Args:
        titles: List of dicts with keys: title, subtitle, tagline, output_filename
        color_scheme: Default color scheme
    
    Returns:
        List of generated thumbnail paths
    """
    results = []
    
    for item in titles:
        try:
            path = generate_thumbnail(
                title=item.get('title', 'Video'),
                subtitle=item.get('subtitle'),
                tagline=item.get('tagline'),
                color_scheme=item.get('color_scheme', color_scheme),
                style=item.get('style', 'standard'),
                output_filename=item.get('output_filename')
            )
            results.append(path)
        except Exception as e:
            print(f"Error generating thumbnail for '{item.get('title', 'unknown')}': {e}")
            results.append(None)
    
    return results


def generate_thumbnail_from_video_materials(video_materials: dict,
                                            color_scheme: str = 'professional') -> str:
    """
    Generate a thumbnail from video pipeline materials.
    
    Args:
        video_materials: Dict from video_pipeline.process_content_to_video
        color_scheme: Color scheme to use
    
    Returns:
        Path to generated thumbnail
    """
    title = video_materials.get('title', 'Video')
    
    # Extract topic for subtitle
    description = video_materials.get('metadata', {}).get('source_description', '')
    subtitle = None
    if description:
        # Use first 50 chars of description as subtitle hint
        subtitle = description[:80] + '...' if len(description) > 80 else description
    
    return generate_thumbnail(
        title=title,
        subtitle=subtitle,
        tagline="First Page Strategy",
        color_scheme=color_scheme,
        style='standard',
        output_filename=f"video_{video_materials.get('content_id', 'unknown')}"
    )


def create_thumbnail_with_image(title: str, background_image_path: str,
                                subtitle: str = None,
                                output_filename: str = None) -> str:
    """
    Create a thumbnail using a custom background image.
    
    Args:
        title: Main title text
        background_image_path: Path to background image
        subtitle: Optional subtitle
        output_filename: Custom output filename
    
    Returns:
        Path to generated thumbnail
    """
    # Open and resize background image
    bg = Image.open(background_image_path)
    bg = bg.convert('RGB')
    bg = bg.resize((THUMBNAIL_WIDTH, THUMBNAIL_HEIGHT), Image.Resampling.LANCZOS)
    
    # Apply darkening overlay for text readability
    overlay = Image.new('RGB', (THUMBNAIL_WIDTH, THUMBNAIL_HEIGHT), (0, 0, 0))
    bg = Image.blend(bg, overlay, 0.4)
    
    # Create drawable image
    img = bg.copy()
    draw = ImageDraw.Draw(img)
    
    # Get fonts
    title_font = get_font(FONT_SIZES['title'], bold=True)
    subtitle_font = get_font(FONT_SIZES['subtitle'], bold=False)
    
    # Calculate positions
    center_x = THUMBNAIL_WIDTH // 2
    center_y = THUMBNAIL_HEIGHT // 2
    
    # Wrap and draw title
    title_lines = wrap_title(title, max_chars=40)
    total_height = len(title_lines) * (FONT_SIZES['title'] + 10)
    start_y = center_y - total_height // 2
    
    for i, line in enumerate(title_lines):
        text_width = draw.textlength(line, font=title_font)
        x_pos = center_x - text_width // 2
        y_pos = start_y + (i * (FONT_SIZES['title'] + 10))
        add_text_with_outline(draw, (x_pos, y_pos),
                              line, title_font,
                              (255, 255, 255), (0, 0, 0), 3)
    
    # Draw subtitle if provided
    if subtitle:
        subtitle_y = start_y + total_height + 20
        subtitle_lines = wrap_title(subtitle, max_chars=50)
        for i, line in enumerate(subtitle_lines[:2]):
            text_width = draw.textlength(line, font=subtitle_font)
            x_pos = center_x - text_width // 2
            add_text_with_outline(draw, (x_pos, subtitle_y + (i * 30)),
                                 line, subtitle_font,
                                 (255, 255, 255), (0, 0, 0), 2)
    
    # Generate output filename
    if not output_filename:
        safe_title = ''.join(c if c.isalnum() or c in ' -_' else '_' for c in title)
        safe_title = safe_title[:50].strip()
        output_filename = f"thumb_custom_{safe_title}"
    
    output_path = THUMBNAIL_DIR / f"{output_filename}.jpg"
    img.save(output_path, 'JPEG', quality=95, optimize=True)
    
    return str(output_path)


if __name__ == "__main__":
    print("First Page Strategy - Thumbnail Generator")
    print("=" * 40)
    
    # Demo thumbnails
    demo_titles = [
        {
            'title': 'How to Dominate Search Results',
            'subtitle': 'The complete content strategy guide',
            'color_scheme': 'professional'
        },
        {
            'title': '5 Tips for Better LinkedIn Content',
            'subtitle': 'Boost your professional visibility today',
            'color_scheme': 'bold'
        },
        {
            'title': 'Why Most Content Fails',
            'subtitle': 'And how to fix it',
            'color_scheme': 'modern'
        }
    ]
    
    print("\nGenerating demo thumbnails...")
    for demo in demo_titles:
        path = generate_thumbnail(
            title=demo['title'],
            subtitle=demo.get('subtitle'),
            color_scheme=demo.get('color_scheme', 'professional')
        )
        print(f"  Created: {path}")
    
    print(f"\nAll thumbnails saved to: {THUMBNAIL_DIR}")
