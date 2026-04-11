#!/usr/bin/env python3
"""
AI-Powered Script Generator for Educational YouTube Videos
Generates complete, production-ready scripts with hook, body, visuals, and CTA.
"""

import json
import re
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ScriptSection:
    """Represents a section of the video script."""
    timing: str
    content: str
    visual_cue: str
    narration: str


@dataclass
class YouTubeScript:
    """Complete YouTube educational video script."""
    title: str
    hook: ScriptSection
    body_sections: List[ScriptSection]
    closing: ScriptSection
    cta: str
    metadata: Dict


class EducationalScriptGenerator:
    """Generates optimized YouTube educational scripts using proven patterns."""
    
    # Proven hook patterns from successful educational channels
    HOOK_PATTERNS = [
        "counter_intuitive",
        "common_misconception", 
        "mind_blowing_fact",
        "real_world_problem",
        "simple_explanation",
        "story_intro"
    ]
    
    def __init__(self):
        self.generation_count = 0
    
    def generate_script(self, topic: str, subject: str = "general", 
                       target_length: int = 600, style: str = "standard") -> YouTubeScript:
        """
        Generate a complete YouTube educational script.
        
        Args:
            topic: The main topic to cover
            subject: Subject area (math, physics, engineering, cs, finance, general)
            target_length: Target video length in seconds (default 10 minutes)
            style: Script style (standard, engaging, technical, beginner_friendly)
        
        Returns:
            YouTubeScript object with all sections
        """
        self.generation_count += 1
        
        # Parse topic into components
        title = self._generate_title(topic, subject)
        hook = self._generate_hook(topic, subject, style)
        body = self._generate_body(topic, subject, target_length, style)
        closing = self._generate_closing(topic, subject)
        cta = self._generate_cta(topic, subject)
        metadata = self._generate_metadata(topic, subject, target_length)
        
        return YouTubeScript(
            title=title,
            hook=hook,
            body_sections=body,
            closing=closing,
            cta=cta,
            metadata=metadata
        )
    
    def _generate_title(self, topic: str, subject: str) -> str:
        """Generate clickable YouTube title using proven patterns."""
        patterns = [
            "[Topic] Explained in [Timeframe]",
            "The Ultimate Guide to [Topic]",
            "[Topic] - Everything You Need to Know",
            "How [Topic] Actually Works",
            "[Topic]: A Simple Explanation",
            "Why [Topic] Matters More Than You Think"
        ]
        pattern = patterns[self.generation_count % len(patterns)]
        
        topic_clean = topic.strip()
        if subject.lower() == "math":
            return f"The Complete Guide to {topic_clean} (Step by Step)"
        elif subject.lower() == "physics":
            return f"{topic_clean}: The Physics You Were Never Taught"
        elif subject.lower() == "engineering":
            return f"Engineering Explained: {topic_clean}"
        elif subject.lower() == "cs":
            return f"Understanding {topic_clean} - From Scratch"
        elif subject.lower() == "finance":
            return f"{topic_clean}: The Investor's Perspective"
        else:
            return pattern.replace("[Topic]", topic_clean)
    
    def _generate_hook(self, topic: str, subject: str, style: str) -> ScriptSection:
        """Generate attention-grabbing opening hook (first 30 seconds)."""
        hook_type = self.HOOK_PATTERNS[self.generation_count % len(self.HOOK_PATTERNS)]
        
        hooks = {
            "counter_intuitive": {
                "content": f"Most people think {topic} works this way... but they're completely wrong. Here's why.",
                "visual_cue": "Show common misconception diagram, then cross it out with red X",
                "narration": f"Before we dive into {topic}, I need to correct something most people believe. It's a misconception that even experts often get wrong."
            },
            "common_misconception": {
                "content": f"You've been taught {topic} wrong your entire life. Let me show you the truth.",
                "visual_cue": "Split screen: 'What you think' vs 'What actually happens'",
                "narration": f"If I asked you right now how {topic} works, you'd probably give me the wrong answer. That's not your fault - it's how we were taught."
            },
            "mind_blowing_fact": {
                "content": f"Here's a mind-blowing fact about {topic} that will change how you see everything.",
                "visual_cue": "Show shocking statistic or animation revealing the truth",
                "narration": f"This fact about {topic} blew my mind when I first learned it, and it's going to do the same for you."
            },
            "real_world_problem": {
                "content": f"This problem shows up everywhere in {topic} - and most people solve it wrong.",
                "visual_cue": "Show real-world application or problem scenario",
                "narration": f"Whether you're a student, a professional, or just curious, understanding {topic} will give you an unfair advantage."
            },
            "simple_explanation": {
                "content": f"Let me explain {topic} so simply that you'll wonder why no one told you this before.",
                "visual_cue": "Show simple visual metaphor or analogy illustration",
                "narration": f"By the end of this video, you're going to understand {topic} better than 90% of people who call themselves experts."
            },
            "story_intro": {
                "content": f"I once struggled with {topic} until I learned this one concept. Now it's second nature.",
                "visual_cue": "Show narrator in 'memory' pose, transitioning to explanation mode",
                "narration": f" Stick around for the next 10 minutes because I'm going to share with you the exact framework I use to understand {topic}."
            }
        }
        
        selected_hook = hooks[hook_type]
        return ScriptSection(
            timing="0:00 - 0:30",
            content=selected_hook["content"],
            visual_cue=selected_hook["visual_cue"],
            narration=selected_hook["narration"]
        )
    
    def _generate_body(self, topic: str, subject: str, target_length: int, 
                      style: str) -> List[ScriptSection]:
        """Generate main content sections with timing and visual cues."""
        body_sections = []
        
        # Calculate section timing based on target length
        # Hook: 30s, Closing: 60s, CTA: 30s = 120s fixed
        # Body gets remaining time, divided into 4-6 sections
        body_time = target_length - 120
        
        if subject.lower() == "math":
            sections = self._math_content(topic, body_time)
        elif subject.lower() == "physics":
            sections = self._physics_content(topic, body_time)
        elif subject.lower() == "engineering":
            sections = self._engineering_content(topic, body_time)
        elif subject.lower() == "cs":
            sections = self._cs_content(topic, body_time)
        elif subject.lower() == "finance":
            sections = self._finance_content(topic, body_time)
        else:
            sections = self._general_content(topic, body_time)
        
        return sections
    
    def _math_content(self, topic: str, body_time: int) -> List[ScriptSection]:
        """Generate calculus/algebra/etc content sections."""
        sections = []
        
        # Foundation section
        sections.append(ScriptSection(
            timing="0:30 - 2:00",
            content=f"Foundation: What {topic} actually means",
            visual_cue="Manim: Show geometric interpretation, move from concrete to abstract",
            narration=f"Let's start with the fundamentals. To understand {topic}, we first need to understand what it really represents - not the formula, but the concept behind it."
        ))
        
        # Core concept
        sections.append(ScriptSection(
            timing="2:00 - 4:00",
            content=f"Core Concept: The key principle",
            visual_cue="Manim: Step-by-step derivation with color-coded elements",
            narration=f"Now here's the key principle that makes {topic} work. Pay close attention to this part because everything else builds on this foundation."
        ))
        
        # Example 1
        sections.append(ScriptSection(
            timing="4:00 - 6:00",
            content=f"Example 1: Simple application",
            visual_cue="Manim: Animated problem solving with annotations",
            narration=f"Let's work through our first example. I'll solve this step by step so you can see exactly how to apply the concept."
        ))
        
        # Example 2
        sections.append(ScriptSection(
            timing="6:00 - 8:00",
            content=f"Example 2: Building complexity",
            visual_cue="Manim: More complex example with visual scaffolding",
            narration=f"Now that you understand the basics, let's tackle something more challenging. This is where most students get lost, but not you - not after watching this."
        ))
        
        # Common mistakes
        sections.append(ScriptSection(
            timing="8:00 - 9:00",
            content=f"Common Mistakes to Avoid",
            visual_cue="Manim: Highlight error patterns with warning symbols",
            narration=f"Before we wrap up, let me show you the most common mistakes students make with {topic}. Avoid these and you'll be ahead of 80% of your classmates."
        ))
        
        return sections
    
    def _physics_content(self, topic: str, body_time: int) -> List[ScriptSection]:
        """Generate physics content sections."""
        sections = []
        
        # Intuition first
        sections.append(ScriptSection(
            timing="0:30 - 2:30",
            content=f"Intuition: Understanding the physics",
            visual_cue="Manim: Show physical system with force arrows, motion paths",
            narration=f"Before we touch any equations, let's build the intuition. Physics isn't about memorizing formulas - it's about understanding how the universe works."
        ))
        
        # Core principle
        sections.append(ScriptSection(
            timing="2:30 - 5:00",
            content=f"The Fundamental Principle",
            visual_cue="Manim: Derivation with animated diagrams and free body breakdowns",
            narration=f"Here's the fundamental principle behind {topic}. This single idea explains why things work the way they do. Once this clicks, everything else makes sense."
        ))
        
        # Real world application
        sections.append(ScriptSection(
            timing="5:00 - 7:00",
            content=f"Real World Application",
            visual_cue="Manim: Show technology or natural phenomenon using this principle",
            narration=f"This principle shows up everywhere - from the phone in your pocket to the bridges we build. Let me show you exactly where you'll encounter {topic} in the real world."
        ))
        
        # Problem solving
        sections.append(ScriptSection(
            timing="7:00 - 8:30",
            content=f"Problem Solving Strategy",
            visual_cue="Manim: Solve example problem with structured approach",
            narration=f"Here's my proven strategy for solving any {topic} problem. Follow these steps and you'll never get stuck again."
        ))
        
        # Key takeaways
        sections.append(ScriptSection(
            timing="8:30 - 9:00",
            content=f"Key Takeaways",
            visual_cue="Text overlay: Summary of main points",
            narration=f"Remember these three things about {topic} and you'll be able to tackle any problem that comes your way."
        ))
        
        return sections
    
    def _engineering_content(self, topic: str, body_time: int) -> List[ScriptSection]:
        """Generate engineering content sections."""
        sections = []
        
        # System overview
        sections.append(ScriptSection(
            timing="0:30 - 2:00",
            content=f"System Overview: How the pieces fit together",
            visual_cue="Manim: Full system diagram with component highlights",
            narration=f"Every engineering system has the same goal: transform inputs into useful outputs. Let's see how that works with {topic}."
        ))
        
        # Analysis method
        sections.append(ScriptSection(
            timing="2:00 - 5:00",
            content=f"Analysis Method: Step by step",
            visual_cue="Manim: Show free body diagrams, equations, calculations",
            narration=f"Here's the exact method engineers use to analyze {topic}. This systematic approach will help you solve even the most complex problems."
        ))
        
        # Design considerations
        sections.append(ScriptSection(
            timing="5:00 - 7:00",
            content=f"Design Considerations",
            visual_cue="Manim: Show design constraints, trade-offs, optimization",
            narration=f"Real engineering isn't just about getting the right answer - it's about understanding trade-offs. Here's what you need to consider when designing with {topic}."
        ))
        
        # Practical example
        sections.append(ScriptSection(
            timing="7:00 - 8:30",
            content=f"Real Engineering Example",
            visual_cue="Manim: Show actual engineering system with analysis",
            narration=f"Let me show you a real example of {topic} in action. This is how engineers actually apply these principles in practice."
        ))
        
        # Pro tips
        sections.append(ScriptSection(
            timing="8:30 - 9:00",
            content=f"Professional Tips",
            visual_cue="Text overlay: Key insights and shortcuts",
            narration=f"After years of working with {topic}, here are the things I wish someone had told me earlier."
        ))
        
        return sections
    
    def _cs_content(self, topic: str, body_time: int) -> List[ScriptSection]:
        """Generate computer science content sections."""
        sections = []
        
        # Concept introduction
        sections.append(ScriptSection(
            timing="0:30 - 2:00",
            content=f"What is [Concept] and Why It Matters",
            visual_cue="Manim: Visual representation of data structure or algorithm flow",
            narration=f"If you can't explain {topic} in simple terms, you don't understand it well enough. Let me change that right now."
        ))
        
        # How it works
        sections.append(ScriptSection(
            timing="2:00 - 4:30",
            content=f"How It Actually Works",
            visual_cue="Manim: Step-by-step animation of the mechanism",
            narration=f"Here's exactly how {topic} works under the hood. Watch this animation carefully - it will make everything else click."
        ))
        
        # Implementation
        sections.append(ScriptSection(
            timing="4:30 - 6:30",
            content=f"Implementation: Code walkthrough",
            visual_cue="Manim: Code with annotations, syntax highlighting, variable tracking",
            narration=f"Let's look at a real implementation. I'll walk through this line by line so you understand exactly what's happening."
        ))
        
        # Performance
        sections.append(ScriptSection(
            timing="6:30 - 8:00",
            content=f"Performance Analysis: Big O and trade-offs",
            visual_cue="Manim: Graph showing time/space complexity, comparison charts",
            narration=f"Now let's talk performance. Understanding time and space complexity is crucial for writing efficient code with {topic}."
        ))
        
        # When to use
        sections.append(ScriptSection(
            timing="8:00 - 9:00",
            content=f"When to Use This vs Alternatives",
            visual_cue="Manim: Decision tree or comparison table",
            narration=f"Here's when to use {topic} and when to choose something else. This is the decision-making framework I use every day."
        ))
        
        return sections
    
    def _finance_content(self, topic: str, body_time: int) -> List[ScriptSection]:
        """Generate finance/investing content sections."""
        sections = []
        
        # Core concept
        sections.append(ScriptSection(
            timing="0:30 - 2:30",
            content=f"The Core Concept: What you need to understand",
            visual_cue="Manim: Financial diagram with money flow arrows",
            narration=f"Finance can seem intimidating, but at its core, it's just about making smart decisions with money. Let me break down {topic} in a way that actually makes sense."
        ))
        
        # Key principle
        sections.append(ScriptSection(
            timing="2:30 - 5:00",
            content=f"Key Principle: The wealth building block",
            visual_cue="Manim: Compound growth visualization, timeline charts",
            narration=f"Here's the key principle that drives everything in {topic}. Understand this one concept and you'll see financial opportunities everywhere."
        ))
        
        # Real example
        sections.append(ScriptSection(
            timing="5:00 - 7:00",
            content=f"Real Numbers: Example calculation",
            visual_cue="Manim: Spreadsheet visualization, number animations",
            narration=f"Let me show you what this looks like with real numbers. I'll walk through a complete example so you can see exactly how to apply this."
        ))
        
        # Common errors
        sections.append(ScriptSection(
            timing="7:00 - 8:30",
            content=f"Mistakes to Avoid: The expensive errors",
            visual_cue="Manim: Show pitfalls with warning indicators",
            narration=f"Most people lose money with {topic} because they make these mistakes. After watching this, you'll know exactly what to avoid."
        ))
        
        # Action steps
        sections.append(ScriptSection(
            timing="8:30 - 9:00",
            content=f"Action Steps: Your roadmap",
            visual_cue="Text overlay: Step-by-step action checklist",
            narration=f"Here's exactly what you should do next to start applying {topic}. These are practical steps anyone can take."
        ))
        
        return sections
    
    def _general_content(self, topic: str, body_time: int) -> List[ScriptSection]:
        """Generate general educational content sections."""
        sections = [
            ScriptSection(
                timing="0:30 - 2:00",
                content=f"Introduction: Why {topic} matters",
                visual_cue="Show engaging visuals related to topic",
                narration=f"Today we're diving deep into {topic}. By the end of this video, you'll have a complete understanding that will serve you for years."
            ),
            ScriptSection(
                timing="2:00 - 4:00",
                content=f"Core Knowledge: The essential concepts",
                visual_cue="Manim: Key concepts with visual explanations",
                narration=f"Let me start with the essential concepts you need to understand. These are the building blocks that make everything else possible."
            ),
            ScriptSection(
                timing="4:00 - 6:00",
                content=f"Deep Dive: Understanding the details",
                visual_cue="Manim: Detailed breakdown with examples",
                narration=f"Now let's dig deeper. I'll show you the nuances that most people miss but are crucial for true understanding."
            ),
            ScriptSection(
                timing="6:00 - 8:00",
                content=f"Applications: Where you'll use this",
                visual_cue="Show real-world applications and examples",
                narration=f"Knowing theory is one thing, but seeing applications is how it becomes useful. Here's where you'll encounter this in the real world."
            ),
            ScriptSection(
                timing="8:00 - 9:00",
                content=f"Summary: What to remember",
                visual_cue="Text overlay: Key takeaways",
                narration=f"Let's wrap up with the key points you need to remember. These are the things that will stick with you long after you close this video."
            )
        ]
        return sections
    
    def _generate_closing(self, topic: str, subject: str) -> ScriptSection:
        """Generate closing section that reinforces learning."""
        return ScriptSection(
            timing="9:00 - 10:00",
            content=f"Wrapping up {topic}",
            visual_cue="Manim: Summary visual, key formula or concept recap",
            narration=f"Let's bring it all together. Today we covered {topic} from every angle. If you remember one thing from this video, make it this: [KEY INSIGHT]. Understanding this gives you a foundation that most people never develop."
        )
    
    def _generate_cta(self, topic: str, subject: str) -> str:
        """Generate call-to-action section."""
        return """If this video helped you understand [TOPIC] better, smash that like button - it really helps the channel and it only takes a second.

If you want to go deeper, I've got more videos on related topics that will take your understanding to the next level. Check those out after this.

And if you're serious about mastering [SUBJECT], hit subscribe and turn on notifications - I post new educational content every week that will give you an unfair advantage.

Drop a comment below: What's the most challenging part of [TOPIC] for you? I read every single comment and I'm here to help.

Thanks for watching, and I'll see you in the next one."""
    
    def _generate_metadata(self, topic: str, subject: str, target_length: int) -> Dict:
        """Generate video metadata."""
        return {
            "topic": topic,
            "subject": subject,
            "target_length_seconds": target_length,
            "generated_at": datetime.now().isoformat(),
            "script_version": "1.0",
            "structure": {
                "hook_seconds": 30,
                "body_seconds": target_length - 120,
                "closing_seconds": 60,
                "cta_seconds": 30
            }
        }
    
    def script_to_markdown(self, script: YouTubeScript) -> str:
        """Convert script to formatted markdown for display/export."""
        output = []
        output.append(f"# {script.title}\n")
        output.append(f"**Subject:** {script.metadata['subject']} | **Length:** {script.metadata['target_length_seconds']}s\n")
        output.append("---\n")
        
        # Hook
        output.append("## HOOK (0:00 - 0:30)\n")
        output.append(f"**Content:** {script.hook.content}\n")
        output.append(f"**Visual Cue:** {script.hook.visual_cue}\n")
        output.append(f"**Narration:** {script.hook.narration}\n")
        output.append("\n---\n")
        
        # Body
        output.append("## BODY\n")
        for i, section in enumerate(script.body_sections, 1):
            output.append(f"### Section {i}: {section.content} [{section.timing}]\n")
            output.append(f"**Visual Cue:** {section.visual_cue}\n")
            output.append(f"**Narration:** {section.narration}\n")
            output.append("\n")
        
        # Closing
        output.append("---\n")
        output.append("## CLOSING\n")
        output.append(f"**Timing:** {script.closing.timing}\n")
        output.append(f"**Visual Cue:** {script.closing.visual_cue}\n")
        output.append(f"**Narration:** {script.closing.narration}\n")
        output.append("\n---\n")
        
        # CTA
        output.append("## CALL TO ACTION\n")
        cta_text = script.cta.replace("[TOPIC]", script.metadata['topic']).replace("[SUBJECT]", script.metadata['subject'])
        output.append(cta_text)
        
        return "".join(output)
    
    def script_to_dict(self, script: YouTubeScript) -> Dict:
        """Convert script to dictionary for JSON serialization."""
        return {
            "title": script.title,
            "hook": {
                "timing": script.hook.timing,
                "content": script.hook.content,
                "visual_cue": script.hook.visual_cue,
                "narration": script.hook.narration
            },
            "body_sections": [
                {
                    "timing": s.timing,
                    "content": s.content,
                    "visual_cue": s.visual_cue,
                    "narration": s.narration
                }
                for s in script.body_sections
            ],
            "closing": {
                "timing": script.closing.timing,
                "content": script.closing.content,
                "visual_cue": script.closing.visual_cue,
                "narration": script.closing.narration
            },
            "cta": script.cta,
            "metadata": script.metadata
        }


def main():
    """Interactive script generation."""
    print("=" * 60)
    print("  AI-Powered YouTube Script Generator")
    print("  Educational Video Script Factory")
    print("=" * 60)
    print()
    
    # Get topic
    topic = input("Enter your video topic: ").strip()
    if not topic:
        print("Topic cannot be empty.")
        return
    
    # Get subject
    print("\nAvailable subjects:")
    print("  1. Math (calculus, statistics, linear algebra)")
    print("  2. Physics (mechanics, E&M, thermodynamics)")
    print("  3. Engineering (circuits, statics, dynamics)")
    print("  4. CS (algorithms, data structures, systems)")
    print("  5. Finance (investing, accounting, economics)")
    print("  6. General")
    
    subject_map = {"1": "math", "2": "physics", "3": "engineering", "4": "cs", "5": "finance", "6": "general"}
    subject_num = input("\nSelect subject (1-6): ").strip()
    subject = subject_map.get(subject_num, "general")
    
    # Get target length
    print("\nTarget video length:")
    print("  1. Short (5 minutes / 300 seconds)")
    print("  2. Medium (10 minutes / 600 seconds)")
    print("  3. Long (15 minutes / 900 seconds)")
    print("  4. Extended (20 minutes / 1200 seconds)")
    
    length_map = {"1": 300, "2": 600, "3": 900, "4": 1200}
    length_num = input("\nSelect length (1-4): ").strip()
    target_length = length_map.get(length_num, 600)
    
    print("\n" + "=" * 60)
    print("  Generating script...")
    print("=" * 60)
    
    # Generate script
    generator = EducationalScriptGenerator()
    script = generator.generate_script(topic, subject, target_length)
    
    # Output options
    print("\nScript Generated Successfully!\n")
    print("-" * 60)
    print(script_to_markdown(script))
    
    # Save option
    save = input("\nSave script to JSON file? (y/n): ").strip().lower()
    if save == 'y':
        filename = f"script_{topic.replace(' ', '_').lower()}_{script.metadata['generated_at'][:10]}.json"
        with open(filename, 'w') as f:
            json.dump(generator.script_to_dict(script), f, indent=2)
        print(f"Script saved to: {filename}")


def script_to_markdown(script: YouTubeScript) -> str:
    """Standalone function to convert script to markdown."""
    generator = EducationalScriptGenerator()
    return generator.script_to_markdown(script)


if __name__ == "__main__":
    main()
