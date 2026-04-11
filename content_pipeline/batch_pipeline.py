"""
Batch Content Pipeline for Educational YouTube Videos
End-to-end automated content creation workflow
"""

import json
import os
import subprocess
import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict, field
from pathlib import Path
import random


@dataclass
class VideoContent:
    """Represents a single video content piece."""
    title: str
    topic: str
    subject: str  # math, physics, engineering, etc.
    description: str = ""
    script: str = ""
    tags: List[str] = field(default_factory=list)
    timestamps: List[Dict[str, str]] = field(default_factory=list)
    thumbnail_template: str = "general"
    thumbnail_path: str = ""
    video_path: str = ""
    duration_estimate: int = 600  # seconds
    status: str = "concept"  # concept, script, animation, thumbnail, ready, uploaded
    created_at: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ContentBatch:
    """A batch of videos to create together."""
    batch_name: str
    videos: List[VideoContent]
    created_at: str = ""
    output_dir: str = "./output"
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.datetime.now().isoformat()


class TopicGenerator:
    """Generates video topics based on subject areas."""
    
    TOPIC_TEMPLATES = {
        'math': [
            "Understanding {concept} in {time_frame}",
            "{concept}: The Complete Guide",
            "Why {concept} is Easier Than You Think",
            "{concept} Explained in {minutes} Minutes",
            "Mastering {concept} Step by Step",
            "The Secret to {concept}",
            "{concept} - Everything You Need to Know",
        ],
        'physics': [
            "How {concept} Actually Works",
            "{concept}: Physics Explained",
            "Why Does {concept} Happen?",
            "{concept} - Visual Explanation",
            "The Science Behind {concept}",
            "{concept} Explained Simply",
        ],
        'engineering': [
            "How to Build {concept}",
            "{concept}: Engineering Principles",
            "The Engineering of {concept}",
            "Building {concept} from Scratch",
            "{concept} Explained for Engineers",
        ],
        'chemistry': [
            "The Chemistry of {concept}",
            "{concept}: A Chemical Breakdown",
            "Why {concept} Happens at Molecular Level",
            "{concept} Explained Simply",
        ],
        'general': [
            "Understanding {concept}",
            "{concept}: The Complete Guide",
            "Everything About {concept}",
            "{concept} Explained",
        ],
    }
    
    CONCEPTS = {
        'math': ['Calculus', 'Linear Algebra', 'Statistics', 'Probability', 'Trigonometry', 
                 'Differential Equations', 'Series', 'Limits', 'Derivatives', 'Integrals'],
        'physics': ['Newton\'s Laws', 'Quantum Mechanics', 'Relativity', 'Waves', 'Thermodynamics',
                   'Electromagnetism', 'Optics', 'Motion', 'Energy', 'Momentum'],
        'engineering': ['Bridges', 'Circuits', 'Engines', 'Structures', 'Materials',
                       'Control Systems', 'Signal Processing', 'Machine Learning'],
        'chemistry': ['Chemical Bonds', 'Reactions', 'Organic Chemistry', 'Electrochemistry',
                     'Solutions', 'Acids and Bases', 'Redox Reactions'],
        'general': ['Scientific Method', 'Research', 'Data Analysis', 'Problem Solving'],
    }
    
    @classmethod
    def generate_topics(cls, subject: str, count: int = 5) -> List[str]:
        """Generate random topics for a subject."""
        templates = cls.TOPIC_TEMPLATES.get(subject, cls.TOPIC_TEMPLATES['general'])
        concepts = cls.CONCEPTS.get(subject, cls.CONCEPTS['general'])
        
        topics = []
        for _ in range(count):
            template = random.choice(templates)
            concept = random.choice(concepts)
            
            time_frames = ['10 Minutes', '15 Minutes', '30 Minutes', 'One Video']
            minutes = random.choice(['5', '10', '15', '30'])
            
            topic = template.format(
                concept=concept,
                time_frame=random.choice(time_frames),
                minutes=minutes
            )
            topics.append(topic)
        
        return topics


class ScriptGenerator:
    """Generates video scripts based on topics."""
    
    SCRIPT_TEMPLATE = """# {title}

## Hook (0:00 - 0:30)
[OPENING: Eye-catching visual or question]
Have you ever wondered how {topic} works? Today, we're going to break it down
in a way that makes sense.

## Introduction (0:30 - 1:00)
[VISUAL: Topic overview]
Welcome back to [Channel Name]! I'm [Name], and in this video, we're diving deep
into {topic}. By the end of this video, you'll understand the core concepts and
be able to apply them.

## Main Content ({duration})
{timestamps_section}

## Conclusion (Final 30 seconds)
[VISUAL: Summary]
So to recap what we learned today:
- Key point 1
- Key point 2
- Key point 3

If you found this helpful, don't forget to like, subscribe, and hit that bell
notification so you don't miss our next video!

## Credits
[END SCREEN: Related videos, playlists]
"""

    @classmethod
    def generate_script(cls, title: str, topic: str, subject: str,
                        duration_minutes: int = 10) -> str:
        """Generate a script for a video topic."""
        timestamps = []
        sections = duration_minutes // 3
        
        for i in range(sections):
            timestamp = f"{i * 3}:00"
            section_name = f"Section {i + 1}: Part {topic}"
            timestamps.append(f"- {timestamp} - {section_name}")
        
        timestamps_section = "\n".join(f"{i+1}. {ts}" for i, ts in enumerate(timestamps))
        
        script = cls.SCRIPT_TEMPLATE.format(
            title=title,
            topic=topic,
            duration=f"{duration_minutes} minutes",
            timestamps_section=timestamps_section
        )
        
        return script


class MetadataGenerator:
    """Generates YouTube metadata (title, description, tags, timestamps)."""
    
    YOUTUBE_TEMPLATE = """{title}

{description}

━━━━━━━ LINKS ━━━━━━
Website: [Your Website]
Patreon: [Your Patreon]
Discord: [Discord Link]

━━━━━━━ TIMESTAMPS ━━━━━━
{timestamps}

━━━━━━━ RELATED VIDEOS ━━━━━━
[Related Video 1]
[Related Video 2]
[Related Video 3]

━━━━━━━ ABOUT THIS VIDEO ━━━━━━
{about}

━━━━━━━ TAGS ━━━━━━
{tags}
"""
    
    @classmethod
    def generate_description(cls, title: str, topic: str, subject: str,
                              timestamps: List[Dict[str, str]]) -> str:
        """Generate YouTube video description."""
        timestamp_lines = []
        for ts in timestamps:
            timestamp_lines.append(f"{ts['time']} - {ts['label']}")
        
        about = f"In this video, we explore {topic} in detail. " \
                f"This is perfect for students learning {subject} or " \
                f"anyone curious about the subject."
        
        tags = f"{subject}, {topic.replace(' ', ', ')}, education, tutorial, " \
               f"learn {subject.lower()}, {subject.lower()} for beginners"
        
        description = cls.YOUTUBE_TEMPLATE.format(
            title=title,
            description=f"In this comprehensive video about {topic}, we break down "
                       f"the core concepts and make them easy to understand.",
            timestamps="\n".join(timestamp_lines),
            about=about,
            tags=tags
        )
        
        return description
    
    @classmethod
    def generate_tags(cls, topic: str, subject: str, count: int = 15) -> List[str]:
        """Generate YouTube tags."""
        base_tags = [
            subject.lower(),
            'education',
            'tutorial',
            'learn',
            'study',
            'explained',
            'concept',
            'beginner',
            'intermediate',
        ]
        
        topic_words = topic.lower().split()
        topic_tags = [w for w in topic_words if len(w) > 3]
        
        all_tags = base_tags + topic_tags
        return list(set(all_tags))[:count]
    
    @classmethod
    def generate_timestamps(cls, script: str, interval_minutes: int = 3) -> List[Dict[str, str]]:
        """Generate timestamps from script sections."""
        timestamps = []
        lines = script.split('\n')
        
        current_time = 0
        for line in lines:
            line = line.strip()
            if line.startswith('## ') or line.startswith('- '):
                label = line.replace('## ', '').replace('- ', '').strip()
                if label and label != "Hook (0:00 - 0:30)":
                    minutes = current_time // 60
                    seconds = current_time % 60
                    time_str = f"{minutes}:{seconds:02d}"
                    timestamps.append({'time': time_str, 'label': label})
                    current_time += interval_minutes * 60
        
        return timestamps[:10]  # Max 10 timestamps


class BatchPipeline:
    """
    Orchestrates the full content creation pipeline:
    Topic Selection -> Script Generation -> Manim Animation -> Thumbnail -> Metadata
    """
    
    def __init__(self, output_dir: str = "./content_output"):
        self.output_dir = output_dir
        self.workflow_file = os.path.join(output_dir, "workflow.json")
        os.makedirs(output_dir, exist_ok=True)
    
    def create_workflow(self, batch: ContentBatch) -> str:
        """Save workflow to JSON file."""
        workflow_data = {
            'batch_name': batch.batch_name,
            'created_at': batch.created_at,
            'output_dir': batch.output_dir,
            'videos': [asdict(v) for v in batch.videos]
        }
        
        with open(self.workflow_file, 'w') as f:
            json.dump(workflow_data, f, indent=2)
        
        return self.workflow_file
    
    def load_workflow(self, workflow_file: str = None) -> ContentBatch:
        """Load workflow from JSON file."""
        if workflow_file is None:
            workflow_file = self.workflow_file
        
        with open(workflow_file, 'r') as f:
            data = json.load(f)
        
        videos = [VideoContent(**v) for v in data['videos']]
        batch = ContentBatch(
            batch_name=data['batch_name'],
            videos=videos,
            created_at=data['created_at'],
            output_dir=data['output_dir']
        )
        
        return batch
    
    def generate_batch(self, subject: str, count: int = 5,
                      batch_name: str = None) -> ContentBatch:
        """Generate a batch of video content."""
        if batch_name is None:
            batch_name = f"{subject.title()}_Batch_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        topics = TopicGenerator.generate_topics(subject, count)
        
        videos = []
        for topic in topics:
            video = VideoContent(
                title=topic,
                topic=topic,
                subject=subject,
                status="concept"
            )
            videos.append(video)
        
        batch = ContentBatch(
            batch_name=batch_name,
            videos=videos,
            output_dir=self.output_dir
        )
        
        self.create_workflow(batch)
        return batch
    
    def process_concept_to_script(self, video: VideoContent) -> VideoContent:
        """Generate script from concept."""
        video.script = ScriptGenerator.generate_script(
            title=video.title,
            topic=video.topic,
            subject=video.subject
        )
        video.status = "script"
        return video
    
    def process_script_to_animation(self, video: VideoContent, 
                                    manim_scene: str = None) -> VideoContent:
        """
        Create Manim animation from script.
        Note: This requires Manim to be installed.
        """
        if manim_scene is None:
            manim_scene = f"""
from manim import *

class {video.subject.title().replace(' ', '')}Scene(Scene):
    def construct(self):
        # Basic animation placeholder
        text = Text("{video.topic}")
        self.play(Write(text))
        self.wait()
"""
        
        # Save scene file
        scene_dir = os.path.join(self.output_dir, "scenes")
        os.makedirs(scene_dir, exist_ok=True)
        
        scene_file = os.path.join(scene_dir, f"{video.topic.replace(' ', '_')[:30]}.py")
        with open(scene_file, 'w') as f:
            f.write(manim_scene)
        
        video.video_path = scene_file
        video.status = "animation"
        return video
    
    def process_animation_to_thumbnail(self, video: VideoContent,
                                       template: str = "general") -> VideoContent:
        """Generate thumbnail for video."""
        from thumbnail_templates import ThumbnailTemplates
        
        thumb_gen = ThumbnailTemplates(output_dir=os.path.join(self.output_dir, "thumbnails"))
        
        template_map = {
            'math': thumb_gen.template_math_equation,
            'physics': thumb_gen.template_physics_diagram,
            'engineering': thumb_gen.template_engineering_blueprint,
            'chemistry': thumb_gen.template_chemistry,
            'biology': thumb_gen.template_biology,
            'history': thumb_gen.template_history,
            'cs': thumb_gen.template_cs_terminal,
            'general': thumb_gen.template_general_icon,
        }
        
        template_func = template_map.get(video.subject, template_map['general'])
        img = template_func(video.title, video.subject.upper())
        
        thumb_filename = f"{video.topic.replace(' ', '_')[:30]}_thumb.png"
        thumb_path = thumb_gen.save_thumbnail(img, thumb_filename)
        
        video.thumbnail_template = template
        video.thumbnail_path = thumb_path
        video.status = "thumbnail"
        return video
    
    def process_thumbnail_to_metadata(self, video: VideoContent) -> VideoContent:
        """Generate metadata from completed video."""
        video.description = MetadataGenerator.generate_description(
            title=video.title,
            topic=video.topic,
            subject=video.subject,
            timestamps=video.timestamps
        )
        
        video.tags = MetadataGenerator.generate_tags(
            topic=video.topic,
            subject=video.subject
        )
        
        if not video.timestamps:
            video.timestamps = MetadataGenerator.generate_timestamps(video.script)
        
        video.status = "ready"
        return video
    
    def process_video_full(self, video: VideoContent, 
                          generate_animation: bool = False) -> VideoContent:
        """Process a single video through the full pipeline."""
        # Concept -> Script
        video = self.process_concept_to_script(video)
        print(f"  [SCRIPT] Generated for: {video.title}")
        
        # Script -> Animation (if enabled)
        if generate_animation:
            video = self.process_script_to_animation(video)
            print(f"  [ANIMATION] Created scene for: {video.title}")
        
        # Animation/Concept -> Thumbnail
        video = self.process_animation_to_thumbnail(video)
        print(f"  [THUMBNAIL] Created: {video.thumbnail_path}")
        
        # Thumbnail -> Metadata
        video = self.process_thumbnail_to_metadata(video)
        print(f"  [METADATA] Generated for: {video.title}")
        
        return video
    
    def run_pipeline(self, batch: ContentBatch = None,
                     subject: str = "math",
                     count: int = 3,
                     generate_animation: bool = False) -> ContentBatch:
        """Run the full pipeline for a batch of videos."""
        if batch is None:
            batch = self.generate_batch(subject, count)
        
        print(f"\n{'='*60}")
        print(f"Running Content Pipeline: {batch.batch_name}")
        print(f"{'='*60}\n")
        
        for i, video in enumerate(batch.videos):
            print(f"Processing video {i+1}/{len(batch.videos)}: {video.title}")
            
            try:
                video = self.process_video_full(video, generate_animation)
                batch.videos[i] = video
            except Exception as e:
                print(f"  ERROR processing {video.title}: {e}")
                video.status = f"error: {str(e)}"
        
        # Save updated workflow
        self.create_workflow(batch)
        
        print(f"\n{'='*60}")
        print(f"Pipeline Complete! Output: {self.output_dir}")
        print(f"{'='*60}\n")
        
        return batch
    
    def export_upload_package(self, video: VideoContent) -> str:
        """Export a complete upload package for a video."""
        package_dir = os.path.join(self.output_dir, "upload_packages", 
                                   video.topic.replace(' ', '_')[:30])
        os.makedirs(package_dir, exist_ok=True)
        
        # Save metadata files
        with open(os.path.join(package_dir, "title.txt"), 'w') as f:
            f.write(video.title)
        
        with open(os.path.join(package_dir, "description.txt"), 'w') as f:
            f.write(video.description)
        
        with open(os.path.join(package_dir, "tags.txt"), 'w') as f:
            f.write(','.join(video.tags))
        
        with open(os.path.join(package_dir, "timestamps.txt"), 'w') as f:
            for ts in video.timestamps:
                f.write(f"{ts['time']} - {ts['label']}\n")
        
        with open(os.path.join(package_dir, "script.txt"), 'w') as f:
            f.write(video.script)
        
        # Copy thumbnail
        if video.thumbnail_path and os.path.exists(video.thumbnail_path):
            import shutil
            thumb_dest = os.path.join(package_dir, "thumbnail.png")
            shutil.copy(video.thumbnail_path, thumb_dest)
        
        # Save video info JSON
        with open(os.path.join(package_dir, "video_info.json"), 'w') as f:
            json.dump(asdict(video), f, indent=2)
        
        return package_dir


# CLI Interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Batch Content Pipeline")
    parser.add_argument('--subject', '-s', default='math',
                       choices=['math', 'physics', 'engineering', 'chemistry', 'biology', 'general'],
                       help='Subject area')
    parser.add_argument('--count', '-c', type=int, default=3,
                       help='Number of videos to generate')
    parser.add_argument('--output', '-o', default='./content_output',
                       help='Output directory')
    parser.add_argument('--animation', '-a', action='store_true',
                       help='Generate Manim animations')
    parser.add_argument('--export', '-e', type=int, metavar='INDEX',
                       help='Export upload package for video at index')
    parser.add_argument('--batch-name', '-b',
                       help='Custom batch name')
    
    args = parser.parse_args()
    
    pipeline = BatchPipeline(output_dir=args.output)
    
    if args.export is not None:
        # Export specific video package
        batch = pipeline.load_workflow()
        if 0 <= args.export < len(batch.videos):
            package_dir = pipeline.export_upload_package(batch.videos[args.export])
            print(f"Exported to: {package_dir}")
        else:
            print(f"Invalid index: {args.export}")
    else:
        # Run full pipeline
        batch = pipeline.run_pipeline(
            subject=args.subject,
            count=args.count,
            generate_animation=args.animation
        )
        
        print("\nGenerated Videos:")
        for i, video in enumerate(batch.videos):
            print(f"\n{i+1}. {video.title}")
            print(f"   Status: {video.status}")
            print(f"   Subject: {video.subject}")
            print(f"   Thumbnail: {video.thumbnail_path}")
            print(f"   Tags: {', '.join(video.tags[:5])}...")
