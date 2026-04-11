#!/usr/bin/env python3
"""
video_topics.py — First Page Strategy YouTube Content Generator

Reads topics from content_generator.py output (or direct input) and generates
YouTube-ready titles, descriptions, tags, and thumbnail concepts.

Usage:
    python video_topics.py --topic "SEO strategies for healthcare"
    python video_topics.py --interactive
    python video_topics.py --batch topics_list.txt
"""

import argparse
import random
import sys
from datetime import datetime
from typing import Optional

# ─── Templates ────────────────────────────────────────────────────────────────

TITLE_PATTERNS = [
    "Why Your {topic} Is Killing Your Rankings (And What To Do Instead)",
    "The {topic} Mistake Most Businesses Make — {year} Edition",
    "I Tested {topic} For 90 Days — Here's What Actually Works",
    "{topic}: The Strategy Nobody Talks About",
    "How To Master {topic} In 2025 (Step-By-Step)",
    "The Hidden Truth Behind {topic} (Industry Insider)",
    "{topic} Case Study: {result} In Just {timeframe}",
    "Stop Doing {topic} Wrong — Here's The Framework",
    "{topic} That Grew Our Clients' Traffic By {metric}",
    "Why {topic} Is The #1 Growth Lever You're Ignoring",
]

DESCRIPTION_TEMPLATE = """📊 IN THIS VIDEO:
{hook_timestamp} - {hook}
{problem_timestamp} - {problem}
{solution_timestamp} - {solution}
{casestudy_timestamp} - {casestudy}
{takeaways_timestamp} - Key Takeaways & Action Items

📌 QUICK LINKS:
→ Free SEO Audit: [insert_link]
→ Related: [insert_link]
→ Subscribe: [insert_link]

#{category} #FirstPageStrategy #SEO #DigitalMarketing #ContentStrategy

━━━━━━━━━━━━━━━━━━━━━
CHANNEL DESCRIPTION:
First Page Strategy helps ambitious businesses dominate search results and convert visitors into customers. We combine data-driven SEO with conversion-focused content to deliver measurable growth.

#About #ChannelDescription
"""


def generate_title(topic: str, style: str = "default") -> str:
    """Generate a YouTube-optimized title from a topic."""
    year = datetime.now().year
    results = ["2.3x traffic growth", "page 1 rankings", "3x leads in 60 days", "500% organic traffic lift"]
    timeframes = ["30 days", "90 days", "6 months", "one quarter"]
    metrics = ["147%", "312%", "89%", "4.2x"]

    topic_clean = topic.strip()

    if style == "question":
        return f"Why Is {topic_clean} Failing Your Business? | FPS"
    elif style == "case_study":
        return f"{topic_clean}: How We Achieved {random.choice(metrics)} Growth | FPS"
    elif style == "tutorial":
        return f"How To Master {topic_clean} (Complete 2025 Framework) | FPS"
    elif style == "hot_take":
        return f"The SEO Industry Is WRONG About {topic_clean} — Here's Why"
    else:
        pattern = random.choice(TITLE_PATTERNS)
        return pattern.format(
            topic=topic_clean,
            year=year,
            result=random.choice(results),
            timeframe=random.choice(timeframes),
            metric=random.choice(metrics)
        ) + " | FPS"


def generate_description(topic: str, category: str = "SEO") -> str:
    """Generate a full YouTube video description with timestamps."""

    hook = f"Most businesses get {topic} completely wrong — here's the framework that actually works."
    problem = "Breaking down why traditional approaches to this topic fail"
    solution = "The 3-step framework we use with clients to solve this"
    casestudy = "Real example with specific metrics and timeline"
    takeaways = "Action items you can implement this week"

    return DESCRIPTION_TEMPLATE.format(
        hook_timestamp="00:00",
        hook=hook,
        problem_timestamp="00:45",
        problem=problem,
        solution_timestamp="02:30",
        solution=solution,
        casestudy_timestamp="05:00",
        casestudy=casestudy,
        takeaways_timestamp="08:30",
        takeaways=takeaways,
        category=category
    )


def generate_tags(topic: str, count: int = 12) -> list[str]:
    """Generate YouTube tags from a topic."""
    base_tags = [
        topic.strip(),
        f"{topic.strip()} tutorial",
        f"{topic.strip()} 2025",
        "First Page Strategy",
        "SEO strategy",
        "search engine optimization",
        "digital marketing",
        "content marketing",
        "organic traffic",
        "Google rankings",
    ]

    # Long-tail variations
    longtail = [
        f"how to improve {topic.lower()}",
        f"{topic.lower()} best practices",
        f"{topic.lower()} for small business",
        f"{topic.lower()} mistakes",
        f"SEO {topic.lower()}",
        f"{topic.lower()} guide 2025",
    ]

    all_tags = base_tags + longtail
    return all_tags[:count]


def generate_thumbnail_concept(topic: str, style: str = "default") -> dict:
    """Generate thumbnail design concept and metadata."""

    concepts = {
        "default": {
            "layout": "left_text | center_face | right_proof",
            "left_text": f"THIS IS WHY YOUR\n{topic.upper()[:15]}...",
            "face_expression": "shocked or concerned",
            "right_element": "graph trending up with arrow",
            "background": "dark gradient (black to dark gray)",
            "text_color": "white on red banner",
            "font_style": "Impact, all caps",
            "dimensions": "1280x720",
        },
        "case_study": {
            "layout": "center_split | headline_overlay",
            "headline_text": f"{topic[:20].upper()} CASE STUDY",
            "face_expression": "confident, slight smile",
            "proof_element": "percentage badge (e.g., +312%)",
            "background": "office or data visualization",
            "text_color": "white text on semi-transparent black bar",
            "font_style": "Roboto Condensed Bold",
            "dimensions": "1280x720",
        },
        "tutorial": {
            "layout": "top_bar | center_screen | bottom_cta",
            "top_text": f"HOW TO: {topic[:20].upper()}",
            "center_image": "laptop with step-by-step visible",
            "bottom_text": "STEP-BY-STEP GUIDE",
            "background": "clean desk setup or screen recording",
            "text_color": "yellow on black",
            "font_style": "Impact",
            "dimensions": "1280x720",
        },
        "hot_take": {
            "layout": "full_bleed | center_text",
            "main_text": f"THE TRUTH ABOUT\n{topic[:15].upper()}",
            "face_expression": "serious, direct eye contact",
            "accent_color": "red",
            "background": "solid red or gradient",
            "text_color": "white",
            "font_style": "Impact, all caps",
            "dimensions": "1280x720",
        },
        "short_form": {
            "layout": "text_focus | minimal",
            "main_text": f"{topic[:10].upper()}: THE ANSWER",
            "face_expression": "knowing, confident",
            "background": "abstract or branded",
            "text_color": "white on dark",
            "font_style": "Impact",
            "dimensions": "1280x720",
        },
    }

    return concepts.get(style, concepts["default"])


def generate_script_outline(topic: str, style: str = "default", duration: int = 90) -> dict:
    """Generate a video script outline with timestamps."""
    duration = min(max(duration, 60), 900)  # Clamp 1-15 minutes

    scripts = {
        "intro_pattern": {
            "timestamps": [
                (0, 10, "HOOK", f"\"Most businesses are completely wrong about {topic}. Let me show you why — and how to fix it.\""),
                (10, 20, "INTRO", "\"I'm [Name] with First Page Strategy, and over the next [X] minutes, I'm going to break down everything you need to know about [topic].\""),
                (20, 45, "PROBLEM FRAME", "State the common mistake. Give 1 specific example of what goes wrong."),
                (45, 75, "SOLUTION FRAME", "Present the 3-step framework. Visual callout for each step."),
                (75, 90, "CTA", "\"If you want the full breakdown, check the description. Smash that subscribe button if this was valuable.\""),
            ],
            "speaker_notes": [
                "Speak faster in first 5 seconds to retain attention",
                "Make direct eye contact with camera",
                "Gesture toward text overlay on the right",
            ],
        },
        "educational_explainer": {
            "timestamps": [
                (0, 8, "HOOK", f"\"{topic} is the #1 factor most businesses ignore. Here's why it matters.\""),
                (8, 25, "CONTEXT", "Explain the background. What's happening in the industry? Why now?"),
                (25, 55, "CORE CONCEPT", "Break down the mechanism. Use analogy or real-world comparison."),
                (55, 80, "APPLICATION", "How to apply this. Step-by-step. Show screen recording if possible."),
                (80, 90, "SUMMARY + CTA", "Recap 3 key points. Direct to resources. Subscribe prompt."),
            ],
            "speaker_notes": [
                "Use 'think of it like' phrases for complex concepts",
                "Show actual tool/example on screen during Application section",
                "Pause after stating each key point for viewer retention",
            ],
        },
        "personal_story": {
            "timestamps": [
                (0, 12, "HOOK", "\"A client came to us with a problem — their [topic] was costing them $X per month. This is how we fixed it.\""),
                (12, 35, "THE CHALLENGE", "Describe the initial situation. What was broken? What had they tried?"),
                (35, 60, "THE TURNING POINT", "What changed? What strategy did we implement? Why this approach?"),
                (60, 80, "THE RESULT", "Specific numbers. Metrics. What changed for the business."),
                (80, 90, "LESSON + CTA", "\"The biggest lesson? [Key insight]. If you want help with your [topic], link below.\""),
            ],
            "speaker_notes": [
                "Vary your tone — slower during challenge, more energy during result reveal",
                "Pause before stating the result numbers for dramatic effect",
                "Reference specific dates and context for authenticity",
            ],
        },
        "case_study_format": {
            "timestamps": [
                (0, 10, "HOOK", f"\"We took [Client Type] from [Before State] to [After State] in [Timeframe] — using {topic}. Here's the exact playbook.\""),
                (10, 25, "CLIENT CONTEXT", "Background. Industry, size, what they were struggling with."),
                (25, 50, "THE PROCESS", "Step-by-step what we did. Data visualizations of progress."),
                (50, 75, "THE RESULTS", "Concrete metrics. Revenue impact. Ranking improvements."),
                (75, 90, "HOW TO APPLY IT", "\"You can do this too — here's the framework. Full breakdown in description.\""),
            ],
            "speaker_notes": [
                "Use client-type language (\"a SaaS company with $2M ARR\") for relatability",
                "Show graphs/data overlays on screen during results section",
                "Speak with measured confidence — this is proof, not sales pitch",
            ],
        },
        "cta_ending": {
            "timestamps": [
                (0, 8, "RECAP", "\"So to summarize: [Point 1], [Point 2], [Point 3]. That's how you master [topic].\""),
                (8, 30, "DEEP_DIVE_PROMPT", "\"If you want the complete walkthrough — everything covered in this video plus the resources and templates — click the link in the description.\""),
                (30, 50, "COMMUNITY_ASK", "\"Drop a comment below: what's your biggest challenge with [topic]? I read every one.\""),
                (50, 75, "NEXT_VIDEO_HINT", "\"Next week, we're going deeper on [related topic] — make sure you're subscribed so you don't miss it.\""),
                (75, 90, "FINAL_CTA", "\"If this helped you, smash that thumbs up. Subscribe for more. I'll see you in the next one.\""),
            ],
            "speaker_notes": [
                "Make CTA sound natural, not scripted",
                "Reference specific comment question to encourage engagement",
                "End on upward energy — don't trail off",
            ],
        },
    }

    return scripts.get(style, scripts["intro_pattern"])


def format_output(topic: str, style: str = "default") -> str:
    """Format complete YouTube asset package for a topic."""
    title = generate_title(topic, style)
    description = generate_description(topic)
    tags = generate_tags(topic)
    thumbnail = generate_thumbnail_concept(topic, style)
    script = generate_script_outline(topic, style)

    output = [
        "=" * 60,
        "YOUTUBE CONTENT PACKAGE",
        "=" * 60,
        f"\n📌 TOPIC: {topic}",
        f"📐 STYLE: {style}",
        "\n" + "-" * 40,
        "🎬 TITLE",
        "-" * 40,
        title,
        "\n" + "-" * 40,
        "📝 DESCRIPTION",
        "-" * 40,
        description,
        "\n" + "-" * 40,
        "🏷️ TAGS",
        "-" * 40,
        ", ".join(tags),
        "\n" + "-" * 40,
        "🖼️ THUMBNAIL CONCEPT",
        "-" * 40,
        f"Layout: {thumbnail['layout']}",
        f"Text: {thumbnail.get('left_text', thumbnail.get('headline_text', thumbnail.get('main_text', 'N/A')))}",
        f"Expression: {thumbnail['face_expression']}",
        f"Proof Element: {thumbnail.get('proof_element', 'N/A')}",
        f"Colors: {thumbnail['text_color']} on {thumbnail['background']}",
        f"Dimensions: {thumbnail['dimensions']}",
        "\n" + "-" * 40,
        "📄 SCRIPT OUTLINE",
        "-" * 40,
    ]

    for start, end, section, content in script["timestamps"]:
        output.append(f"\n[{start:02d}:{end:02d}] {section}")
        output.append(f"  \"{content}\"")

    if script.get("speaker_notes"):
        output.append("\n🎤 SPEAKER NOTES:")
        for note in script["speaker_notes"]:
            output.append(f"  → {note}")

    output.append("\n" + "=" * 60)
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(
        description="First Page Strategy — YouTube Content Generator"
    )
    parser.add_argument(
        "--topic",
        type=str,
        help="Topic to generate YouTube assets for",
    )
    parser.add_argument(
        "--style",
        type=str,
        default="default",
        choices=["default", "question", "case_study", "tutorial", "hot_take", "short_form"],
        help="Video style/format",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Interactive mode",
    )
    parser.add_argument(
        "--batch",
        type=str,
        help="File with list of topics (one per line)",
    )

    args = parser.parse_args()

    if args.interactive:
        print("\n🎬 YouTube Content Generator — Interactive Mode")
        print("=" * 50)
        topic = input("Enter topic: ").strip()
        style = input("Style [default/question/case_study/tutorial/hot_take/short_form]: ").strip() or "default"
        print(format_output(topic, style))

    elif args.batch:
        try:
            with open(args.batch, "r") as f:
                topics = [line.strip() for line in f if line.strip()]
            for topic in topics:
                print(format_output(topic))
                print("\n\n")
        except FileNotFoundError:
            print(f"Error: File not found: {args.batch}")
            sys.exit(1)

    elif args.topic:
        print(format_output(args.topic, args.style))

    else:
        # Demo output with sample topic
        print("\n🎬 YOUTUBE CONTENT GENERATOR — DEMO MODE")
        print("Usage: python video_topics.py --topic 'SEO strategy' --style default")
        print("-" * 50)
        print(format_output("local SEO for small business", "case_study"))


if __name__ == "__main__":
    main()