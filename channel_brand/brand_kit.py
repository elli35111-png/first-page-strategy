#!/usr/bin/env python3
"""
Brand Guidelines Document for First Page Strategy
Creates a comprehensive brand kit for the channel.
"""

BRAND_NAME = "First Page Strategy"
TAGLINE = "Decode the Algorithm. Dominate the Search."

# Color Palette
COLORS = {
    "primary": "#FF6B35",      # Vibrant Orange - energy, action
    "secondary": "#1A1A2E",    # Deep Navy - authority, professionalism
    "accent": "#16A085",       # Teal - growth, success
    "background_dark": "#0F0F1A",  # Near black for video backgrounds
    "background_light": "#F5F5F7",  # Off-white for thumbnails
    "text_primary": "#FFFFFF",     # White text on dark
    "text_secondary": "#B8B8B8",   # Muted gray
    "highlight": "#F39C12",       # Gold for CTAs and emphasis
}

# Typography
FONTS = {
    "display": "Montserrat",      # Bold headlines, channel name
    "body": "Open Sans",          # Readable body text
    "mono": "JetBrains Mono",     # Code and data displays
}

# Logo Specifications
LOGO = {
    "text": "FPS",
    "full_name": "First Page Strategy",
    "primary_color": COLORS["primary"],
    "secondary_color": COLORS["secondary"],
}

# Visual Style Guidelines
STYLE = {
    "thumbnail_style": "Bold contrast with overlay text",
    "intro_style": "Quick logo reveal with tagline animation",
    "outro_style": "Clean end screen with subscribe button",
    "animation_preset": "Smooth ease-out, 0.5s transitions",
}

# Social Media Handles
HANDLES = {
    "youtube": "@FirstPageStrategy",
    "twitter": "@FirstPageStrat",
    "instagram": "@firstpagestrategy",
}

# Messaging Pillars
MESSAGING = {
    "core_promise": "We make SEO and digital marketing accessible",
    "audience": "Creators, marketers, and business owners who want results",
    "tone": "Professional but approachable, data-driven but practical",
}

def generate_markdown_kit():
    """Generate brand guidelines as markdown."""
    return f"""# First Page Strategy — Brand Kit

## Logo
- **Text Abbreviation:** {LOGO['text']}
- **Full Name:** {LOGO['full_name']}
- **Tagline:** {TAGLINE}

## Color Palette
| Color Name | Hex Code | Usage |
|------------|----------|-------|
| Primary | {COLORS['primary']} | Brand accents, CTAs, highlights |
| Secondary | {COLORS['secondary']} | Backgrounds, authority elements |
| Accent | {COLORS['accent']} | Growth indicators, success states |
| Highlight | {COLORS['highlight']} | Gold accents, special emphasis |
| Dark BG | {COLORS['background_dark']} | Video backgrounds |
| Light BG | {COLORS['background_light']} | Thumbnail backgrounds |

## Typography
- **Display Font:** {FONTS['display']} — Headlines, channel name
- **Body Font:** {FONTS['body']} — Descriptions, text overlays
- **Monospace:** {FONTS['mono']} — Data, code snippets

## Social Handles
- YouTube: {HANDLES['youtube']}
- Twitter/X: {HANDLES['twitter']}
- Instagram: {HANDLES['instagram']}

## Messaging
- **Core Promise:** {MESSAGING['core_promise']}
- **Target Audience:** {MESSAGING['audience']}
- **Tone:** {MESSAGING['tone']}

## Visual Style
- **Thumbnails:** {STYLE['thumbnail_style']}
- **Intro:** {STYLE['intro_style']}
- **Outro:** {STYLE['outro_style']}
- **Animation:** {STYLE['animation_preset']}

---
*Generated for First Page Strategy Channel*
"""

def print_brand_kit():
    """Print and save brand guidelines."""
    kit = generate_markdown_kit()
    print(kit)

if __name__ == "__main__":
    print(generate_markdown_kit())
    print("\n[Brand kit ready for reference]")
