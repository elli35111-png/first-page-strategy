#!/usr/bin/env python3
"""
Script to Audio Converter - Converts YouTube scripts to TTS audio.
Takes a script (from script_factory) and produces timed audio output.
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Optional, Dict, List

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from tts_generator import TTSGenerator, TTSResult, WordTimestamp


class ScriptToAudio:
    """Converts YouTube scripts to TTS audio with proper timing."""
    
    # Average speaking rate (words per minute) for duration estimation
    DEFAULT_WPM = 150
    
    def __init__(self, voice_config_path: Optional[str] = None):
        """Initialize with voice configuration."""
        self.tts = TTSGenerator()
        self.voice_config = self._load_voice_config(voice_config_path)
    
    def _load_voice_config(self, config_path: Optional[str]) -> Dict:
        """Load voice configurations."""
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        
        # Default config
        default_path = Path(__file__).parent / 'voice_configs.json'
        if default_path.exists():
            with open(default_path, 'r') as f:
                return json.load(f)
        
        return {}
    
    def estimate_duration(self, script: str, wpm: float = DEFAULT_WPM) -> float:
        """Estimate audio duration from word count."""
        word_count = len(script.split())
        return (word_count / wpm) * 60  # seconds
    
    def convert(
        self,
        script: str,
        output_path: str,
        style: str = 'educational',
        speed: float = 1.0,
        provider: str = 'auto'
    ) -> TTSResult:
        """
        Convert script to audio.
        
        Args:
            script: Full script text (paragraphs separated by newlines)
            output_path: Path for output audio file
            style: Voice style ('educational', 'energetic', 'calm')
            speed: Speech speed multiplier
            provider: TTS provider to use
            
        Returns:
            TTSResult with audio path, duration, and word timestamps
        """
        # Clean up script
        script = self._clean_script(script)
        
        # Select voice based on style
        voice_id = self._get_voice_for_style(style, provider)
        
        # Generate audio
        result = self.tts.generate(
            text=script,
            output_path=output_path,
            provider=provider,
            voice_id=voice_id,
            speed=speed
        )
        
        return result
    
    def convert_from_file(
        self,
        script_path: str,
        output_path: str,
        style: str = 'educational',
        speed: float = 1.0,
        provider: str = 'auto'
    ) -> TTSResult:
        """Load script from file and convert to audio."""
        with open(script_path, 'r') as f:
            script = f.read()
        
        return self.convert(script, output_path, style, speed, provider)
    
    def convert_batch(
        self,
        scripts: List[str],
        output_dir: str,
        base_name: str = 'audio',
        style: str = 'educational',
        speed: float = 1.0,
        provider: str = 'auto'
    ) -> List[TTSResult]:
        """Convert multiple scripts to audio files."""
        os.makedirs(output_dir, exist_ok=True)
        results = []
        
        for i, script in enumerate(scripts):
            output_path = os.path.join(output_dir, f"{base_name}_{i+1:03d}.mp3")
            result = self.convert(script, output_path, style, speed, provider)
            results.append(result)
        
        return results
    
    def _clean_script(self, script: str) -> str:
        """Clean and format script text."""
        # Remove excessive whitespace
        lines = [line.strip() for line in script.split('\n')]
        lines = [line for line in lines if line]
        return ' '.join(lines)
    
    def _get_voice_for_style(self, style: str, provider: str) -> Optional[str]:
        """Get appropriate voice ID for style."""
        voices = self.voice_config.get(provider, {}).get('voices', {})
        return voices.get(style)


def main():
    """CLI interface for script to audio conversion."""
    parser = argparse.ArgumentParser(description='Convert script to TTS audio')
    parser.add_argument('script', help='Script text or path to script file')
    parser.add_argument('-o', '--output', required=True, help='Output audio file path')
    parser.add_argument('-s', '--style', default='educational',
                        choices=['educational', 'energetic', 'calm'],
                        help='Voice style')
    parser.add_argument('--speed', type=float, default=1.0, help='Speech speed')
    parser.add_argument('-p', '--provider', default='auto',
                        choices=['auto', 'elevenlabs', 'macos_say', 'google_tts'])
    parser.add_argument('-c', '--config', help='Voice config file path')
    parser.add_argument('--is-file', action='store_true',
                        help='Treat script argument as file path')
    
    args = parser.parse_args()
    
    # Load script
    if args.is_file or os.path.isfile(args.script):
        with open(args.script, 'r') as f:
            script = f.read()
    else:
        script = args.script
    
    # Estimate duration
    converter = ScriptToAudio(args.config)
    estimated_duration = converter.estimate_duration(script)
    print(f"Estimated duration: {estimated_duration:.1f}s ({estimated_duration/60:.1f} min)")
    
    # Convert
    try:
        result = converter.convert(
            script=script,
            output_path=args.output,
            style=args.style,
            speed=args.speed,
            provider=args.provider
        )
        
        print(f"✓ Audio generated: {result.audio_path}")
        print(f"  Duration: {result.duration:.2f}s")
        print(f"  Words: {len(result.word_timestamps)}")
        print(f"  Provider: {result.provider}")
        
        # Save timestamps
        ts_path = args.output.rsplit('.', 1)[0] + '_timestamps.json'
        with open(ts_path, 'w') as f:
            json.dump([
                {'word': w.word, 'start': w.start_time, 'end': w.end_time}
                for w in result.word_timestamps
            ], f, indent=2)
        print(f"  Timestamps: {ts_path}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()