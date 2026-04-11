#!/usr/bin/env python3
"""
Sync Timestamps - Generates SRT subtitle files from word-level timestamps.
Takes TTS word timestamps and creates properly formatted subtitle files
that sync with video content.
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class WordTimestamp:
    """Represents a word with its start/end timing."""
    word: str
    start_time: float
    end_time: float


class SubtitleGenerator:
    """Generates SRT subtitles from word timestamps."""
    
    # SRT format requires specific timing precision
    TIMESTAMP_FORMAT = "{:02d}:{:02d}:{:02d},{:03d}"
    
    # Group words into subtitle chunks for readability
    DEFAULT_CHUNK_SIZE = 8  # words per subtitle line
    DEFAULT_MIN_DURATION = 0.5  # minimum seconds per subtitle
    DEFAULT_MAX_DURATION = 5.0  # maximum seconds per subtitle
    
    def __init__(self):
        pass
    
    def load_timestamps(self, json_path: str) -> List[WordTimestamp]:
        """Load word timestamps from JSON file."""
        with open(json_path, 'r') as f:
            data = json.load(f)
        
        return [WordTimestamp(w['word'], w['start'], w['end']) for w in data]
    
    def load_from_tts_result(self, tts_result_path: str) -> List[WordTimestamp]:
        """Load timestamps from TTS result (same structure as JSON)."""
        return self.load_timestamps(tts_result_path)
    
    def format_timestamp(self, seconds: float) -> str:
        """Format seconds as SRT timestamp (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return self.TIMESTAMP_FORMAT.format(hours, minutes, secs, millis)
    
    def group_words_into_lines(
        self,
        words: List[WordTimestamp],
        max_words_per_line: int = 8,
        max_duration: float = 5.0
    ) -> List[List[WordTimestamp]]:
        """
        Group words into subtitle lines.
        
        Breaks between words where natural pause would occur (punctuation)
        or when max_words/max_duration is reached.
        """
        lines = []
        current_line = []
        current_duration = 0.0
        
        for word_ts in words:
            current_line.append(word_ts)
            current_duration = word_ts.end_time - current_line[0].start_time
            
            # Check if we should end the line
            is_punctuation = any(c in word_ts.word for c in '.!?;:,')
            is_too_long = len(current_line) >= max_words_per_line
            is_too_long_duration = current_duration >= max_duration
            
            if is_punctuation or is_too_long or is_too_long_duration:
                lines.append(current_line)
                current_line = []
                current_duration = 0.0
        
        # Don't forget the last line
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def generate_srt(
        self,
        timestamps: List[WordTimestamp],
        max_words_per_line: int = DEFAULT_CHUNK_SIZE,
        max_duration: float = DEFAULT_MAX_DURATION,
        min_duration: float = DEFAULT_MIN_DURATION
    ) -> str:
        """
        Generate SRT content from word timestamps.
        
        Args:
            timestamps: List of word timestamps
            max_words_per_line: Maximum words per subtitle line
            max_duration: Maximum duration for a subtitle line
            min_duration: Minimum duration (will expand to this if shorter)
            
        Returns:
            SRT formatted string
        """
        if not timestamps:
            return ""
        
        lines = self.group_words_into_lines(timestamps, max_words_per_line, max_duration)
        
        srt_parts = []
        
        for i, line_words in enumerate(lines, start=1):
            start_time = line_words[0].start_time
            end_time = line_words[-1].end_time
            
            # Enforce minimum duration
            if end_time - start_time < min_duration:
                end_time = start_time + min_duration
            
            # Build text from words
            text = ' '.join(w.word for w in line_words)
            
            # Format SRT entry
            srt_entry = f"{i}\n"
            srt_entry += f"{self.format_timestamp(start_time)} --> {self.format_timestamp(end_time)}\n"
            srt_entry += f"{text}\n"
            
            srt_parts.append(srt_entry)
        
        return '\n'.join(srt_parts)
    
    def save_srt(self, content: str, output_path: str):
        """Save SRT content to file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def generate_from_file(
        self,
        input_json_path: str,
        output_srt_path: str,
        max_words_per_line: int = DEFAULT_CHUNK_SIZE,
        max_duration: float = DEFAULT_MAX_DURATION
    ):
        """Load timestamps and generate SRT file."""
        timestamps = self.load_timestamps(input_json_path)
        srt_content = self.generate_srt(timestamps, max_words_per_line, max_duration)
        self.save_srt(srt_content, output_srt_path)
    
    def merge_srt_with_video(
        self,
        video_path: str,
        srt_path: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        Burn subtitles into video using ffmpeg.
        
        Args:
            video_path: Input video file
            srt_path: SRT subtitle file
            output_path: Output video path (auto-generated if None)
            
        Returns:
            Path to output video with burned subtitles
        """
        if output_path is None:
            base, ext = os.path.splitext(video_path)
            output_path = f"{base}_with_subs{ext}"
        
        cmd = [
            'ffmpeg', '-y',
            '-i', video_path,
            '-vf', f"subtitles='{srt_path}'",
            '-c:a', 'copy',
            output_path
        ]
        
        import subprocess
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg subtitle burn failed: {result.stderr}")
        
        return output_path


class WordToPhonemeMapper:
    """Maps words to approximate phoneme timings for better sync."""
    
    # Common pronunciation patterns for timing adjustment
    SILENT_LETTERS = {
        'h': 0.3,  # H is often silent at start
        'b': 0.5,  # B is sometimes quiet
        'g': 0.5,  # G in -gn pattern
    }
    
    COMMON_WORDS = {
        'the': 0.3,
        'and': 0.3,
        'to': 0.25,
        'of': 0.25,
        'a': 0.2,
        'in': 0.25,
        'is': 0.25,
    }
    
    def adjust_word_timing(self, word: str, base_duration: float) -> float:
        """Adjust word duration based on pronunciation patterns."""
        word_lower = word.lower().strip('.,!?;:"\'')
        
        # Short common words are typically spoken faster
        if word_lower in self.COMMON_WORDS:
            return base_duration * self.COMMON_WORDS[word_lower]
        
        # Check for silent letters
        for letter, factor in self.SILENT_LETTERS.items():
            if letter in word_lower[:2]:
                return base_duration * factor
        
        return base_duration


def main():
    """CLI interface for subtitle generation."""
    parser = argparse.ArgumentParser(description='Generate SRT subtitles from word timestamps')
    parser.add_argument('input', help='Input JSON file with word timestamps')
    parser.add_argument('-o', '--output', required=True, help='Output SRT file path')
    parser.add_argument('-w', '--words-per-line', type=int, default=8,
                        help='Maximum words per subtitle line')
    parser.add_argument('-d', '--max-duration', type=float, default=5.0,
                        help='Maximum duration per subtitle in seconds')
    parser.add_argument('--burn', help='Burn subtitles into video (output path)')
    parser.add_argument('-v', '--video', help='Video file for preview info')
    
    args = parser.parse_args()
    
    generator = SubtitleGenerator()
    
    # Get video duration if provided
    if args.video:
        import subprocess
        result = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', args.video],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            duration = float(result.stdout.strip())
            print(f"Video duration: {duration:.2f}s")
    
    try:
        # Load and generate
        timestamps = generator.load_timestamps(args.input)
        print(f"Loaded {len(timestamps)} word timestamps")
        
        # Generate SRT
        srt_content = generator.generate_srt(
            timestamps,
            max_words_per_line=args.words_per_line,
            max_duration=args.max_duration
        )
        
        # Save
        generator.save_srt(srt_content, args.output)
        print(f"✓ SRT saved: {args.output}")
        
        # Count lines
        line_count = len([l for l in srt_content.split('\n\n') if l])
        print(f"  Subtitle lines: {line_count}")
        
        # Optional: burn into video
        if args.burn and args.video:
            output_video = generator.merge_srt_with_video(args.video, args.output, args.burn)
            print(f"✓ Video with subtitles: {output_video}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()