#!/usr/bin/env python3
"""
Channel Keywords for First Page Strategy
Targets educational and marketing search terms.
"""

# Primary Keywords - High Volume
PRIMARY_KEYWORDS = [
    "YouTube SEO",
    "how to rank on Google",
    "digital marketing for beginners",
    "SEO tutorial 2024",
    "YouTube growth tips",
    "search engine optimization guide",
    "keyword research for YouTube",
    "content marketing strategy",
    "how to get more views on YouTube",
    "SEO basics step by step",
]

# Secondary Keywords - Medium Competition
SECONDARY_KEYWORDS = [
    "first page ranking",
    "YouTube algorithm explained",
    "SEO vs SEM difference",
    "on-page SEO techniques",
    "off-page SEO strategies",
    "technical SEO tutorial",
    "local SEO marketing",
    "video SEO optimization",
    "YouTube thumbnail best practices",
    "SEO keywords research tools",
    "content marketing examples",
    "digital marketing channels",
    "organic traffic growth",
    "search ranking factors",
]

# Long-Tail Keywords - Low Competition
LONG_TAIL_KEYWORDS = [
    "how to rank YouTube video first page",
    "SEO tutorial for beginners step by step",
    "YouTube SEO checklist 2024",
    "how to do keyword research for free",
    "digital marketing strategy for small business",
    "how to get organic traffic without backlinks",
    "YouTube SEO vs Google SEO differences",
    "best free keyword research tools for YouTube",
    "how to optimize video title and description",
    "SEO content writing tips for beginners",
    "how to rank higher on Google in 2024",
    "YouTube monetization strategy for new channels",
    "content marketing plan for beginners",
    "how to find low competition keywords",
    "SEO meta description best practices",
]

# Trending Topics
TRENDING_KEYWORDS = [
    "AI in SEO",
    "ChatGPT for content creation",
    "Google Bard for marketers",
    "video content strategy 2024",
    "shorts vs long-form YouTube",
    "SEO automation tools",
    "voice search SEO",
    "YouTube community posts engagement",
    "creator economy tips",
    "SEO predictions 2025",
]

# Competitor Analysis Keywords
COMPETITOR_KEYWORDS = [
    "Brian Dean SEO",
    "Neil Patel digital marketing",
    "Backlinko YouTube SEO",
    "Ahrefs tutorial",
    "SEMrush keyword research",
    "Tube Buddy features",
    "vidIQ analytics",
]

# Hashtag Recommendations
HASHTAGS = [
    "#YouTubeSEO",
    "#DigitalMarketing",
    "#ContentMarketing",
    "#KeywordResearch",
    "#SEO",
    "#SEOTutorial",
    "#GrowYourChannel",
    "#YouTubeGrowth",
    "#MarketingTips",
    "#FirstPageStrategy",
]

def print_keywords():
    """Display all keyword categories."""
    print("=== PRIMARY KEYWORDS ===")
    for kw in PRIMARY_KEYWORDS:
        print(f"  - {kw}")

    print("\n=== SECONDARY KEYWORDS ===")
    for kw in SECONDARY_KEYWORDS:
        print(f"  - {kw}")

    print("\n=== LONG-TAIL KEYWORDS ===")
    for kw in LONG_TAIL_KEYWORDS:
        print(f"  - {kw}")

    print("\n=== TRENDING TOPICS ===")
    for kw in TRENDING_KEYWORDS:
        print(f"  - {kw}")

    print("\n=== RECOMMENDED HASHTAGS ===")
    for tag in HASHTAGS:
        print(f"  {tag}")

def generate_keyword_report():
    """Generate a keyword strategy report."""
    report = f"""
KEYWORD STRATEGY REPORT
========================

Total Primary Keywords: {len(PRIMARY_KEYWORDS)}
Total Secondary Keywords: {len(SECONDARY_KEYWORDS)}
Total Long-Tail Keywords: {len(LONG_TAIL_KEYWORDS)}
Total Trending Topics: {len(TRENDING_KEYWORDS)}
Total Hashtags: {len(HASHTAGS)}

STRATEGY NOTES:
- Primary keywords for video titles and descriptions
- Secondary keywords for tags and additional metadata
- Long-tail keywords for blog content and niche videos
- Trending keywords for timely content opportunities

TARGET AUDIENCE SEARCH INTENTS:
- Informational: "how to", "tutorial", "guide"
- Commercial: "best", "review", "vs"
- Navigational: "channel name", "brand"
- Transactional: "tools", "services"

Recommended posting frequency per keyword cluster: 2-3 videos/week
"""
    return report


if __name__ == "__main__":
    print_keywords()
    print(generate_keyword_report())
    print("\n[Keywords ready for content planning]")
