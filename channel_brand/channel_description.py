#!/usr/bin/env python3
"""
SEO-Optimized YouTube Channel Description Generator
For the First Page Strategy educational channel.
"""

CHANNEL_NAME = "First Page Strategy"

CHANNEL_DESCRIPTION = """
Welcome to First Page Strategy — your go-to channel for mastering digital marketing and SEO.

What We Offer:
- Search engine optimization tutorials that actually work
- YouTube growth strategies backed by data
- Content marketing frameworks used by top creators
- Keyword research methods that drive real traffic
- Algorithm updates explained simply

Our Mission:
We believe that ranking on the first page of Google and YouTube shouldn't be a mystery. 
Through step-by-step tutorials, case studies, and live demonstrations, we decode the 
algorithms so you can focus on creating great content.

Who This Channel Is For:
- Content creators looking to grow their audience
- Marketers wanting to understand SEO fundamentals
- Business owners seeking to improve their online visibility
- Beginners who want clear, actionable guidance

What Sets Us Apart:
Real results, not theoretical advice. Every strategy we share has been tested 
and refined in real campaigns. We show the data, the process, and the outcomes.

Latest Video Insights:
Subscribe and hit the notification bell to stay updated with the latest 
digital marketing strategies and YouTube algorithm changes.

Business Inquiries: firstpagestrategy@example.com
"""

HASHTAGS = """
#DigitalMarketing #SEO #YouTubeGrowth #ContentMarketing #KeywordResearch 
#SearchEngineOptimization #OnlineMarketing #MarketingTips #YouTubeSEO 
#FirstPageStrategy #MarketingStrategy #GrowYourAudience
"""

def generate_full_description():
    """Generate the complete channel description with sections."""
    return f"""{CHANNEL_DESCRIPTION.strip()}

---
{HASHTAGS.strip()}"""

def print_description():
    """Print description sections clearly."""
    print("=== CHANNEL DESCRIPTION ===")
    print(generate_full_description())
    print("\n=== DESCRIPTION LENGTH ===")
    print(f"Total characters: {len(generate_full_description())}")
    print(f"Approximate words: {len(generate_full_description().split())}")

if __name__ == "__main__":
    print_description()
    print("\n[Description ready for YouTube channel settings]")
