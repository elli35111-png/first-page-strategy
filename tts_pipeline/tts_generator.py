#!/usr/bin/env python3
"""
TTS Generator - Text-to-Speech engine with multiple provider support.
Supports: ElevenLabs API, macOS say command, Google Cloud TTS.
Provides word-level timestamps for subtitle synchronization.
"""

import os
import sys
import json
import subprocess
import tempfile
import re
from pathlib import Path
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
import wave
import struct


@dataclass
class WordTimestamp:
    """Represents a word with its start/end timing."""
    word: str
    start_time: float  # seconds
    end_time: float    # seconds
    
    def to_srt_timestamp(self, index: int) -> str:
        """Convert to SRT format timestamp."""
        def fmt(t):
            h = int(t // 3600)
            m = int((t % 3600) // 60)
            s = int(t % 60)
            ms = int((t % 1) * 1000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        return f"{index}\n{fmt(self.start_time)} --> {fmt(self.end_time)}\n{self.word}"


@dataclass
class TTSResult:
    """Result of TTS generation."""
    audio_path: str
    duration: float
    word_timestamps: List[WordTimestamp]
    provider: str


class TTSGenerator:
    """Main TTS engine with multi-provider support."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize TTS generator with optional config file."""
        self.config = self._load_config(config_path)
        self.providers = {
            'elevenlabs': self._elevenlabs_generate,
            'macos_say': self._macos_say_generate,
            'google_tts': self._google_tts_generate,
        }
    
    def _load_config(self, config_path: Optional[str]) -> Dict:
        """Load voice configuration."""
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        # Default config
        return {
            'elevenlabs': {
                'api_key': os.environ.get('ELEVENLABS_API_KEY', ''),
                'default_voice': '21m00Tcm4TlvDq8ikWAM'
            },
            'google_tts': {
                'credentials_path': os.environ.get('GOOGLE_APPLICATION_CREDENTIALS', ''),
                'default_voice': 'en-US-Neural2'
            },
            'macos_say': {
                'default_voice': 'Alex',
                'available_voices': self._get_macos_voices()
            }
        }
    
    def _get_macos_voices(self) -> List[str]:
        """Get list of available macOS voices."""
        try:
            result = subprocess.run(
                ['say', '-v', '?'],
                capture_output=True,
                text=True,
                timeout=10
            )
            voices = []
            for line in result.stdout.split('\n'):
                match = re.match(r'^([^\s]+)', line)
                if match:
                    voices.append(match.group(1))
            return voices
        except Exception:
            return ['Alex', 'Samantha', 'Victoria', 'Danielle']
    
    def generate(
        self,
        text: str,
        output_path: str,
        provider: str = 'auto',
        voice_id: Optional[str] = None,
        speed: float = 1.0
    ) -> TTSResult:
        """
        Generate TTS audio from text.
        
        Args:
            text: Script/text to convert to speech
            output_path: Path for output audio file
            provider: TTS provider ('elevenlabs', 'macos_say', 'google_tts', 'auto')
            voice_id: Provider-specific voice identifier
            speed: Speech rate (1.0 = normal)
            
        Returns:
            TTSResult with audio path, duration, and word timestamps
        """
        # Auto-select provider based on available APIs
        if provider == 'auto':
            provider = self._detect_provider()
        
        if provider not in self.providers:
            raise ValueError(f"Unknown provider: {provider}")
        
        generator = self.providers[provider]
        return generator(text, output_path, voice_id, speed)
    
    def _detect_provider(self) -> str:
        """Detect best available TTS provider."""
        # Check ElevenLabs first
        if self.config.get('elevenlabs', {}).get('api_key'):
            return 'elevenlabs'
        # Check Google TTS
        if self.config.get('google_tts', {}).get('credentials_path'):
            if os.path.exists(self.config['google_tts']['credentials_path']):
                return 'google_tts'
        # Fall back to macOS say (always available on Mac)
        if sys.platform == 'darwin':
            return 'macos_say'
        raise RuntimeError("No TTS provider available. Set ElevenLabs API key or use macOS.")
    
    def _elevenlabs_generate(
        self,
        text: str,
        output_path: str,
        voice_id: Optional[str],
        speed: float
    ) -> TTSResult:
        """Generate audio using ElevenLabs API."""
        api_key = self.config.get('elevenlabs', {}).get('api_key')
        if not api_key:
            raise RuntimeError("ElevenLabs API key not set")
        
        voice = voice_id or self.config['elevenlabs']['default_voice']
        
        # Prepare API request
        import requests
        
        headers = {
            'Accept': 'audio/mpeg',
            'Content-Type': 'application/json',
            'xi-api-key': api_key
        }
        
        # ElevenLabs supports word-level timestamps
        data = {
            'text': text,
            'voice_settings': {
                'stability': 0.5,
                'similarity_boost': 0.75,
                'speed': speed
            }
        }
        
        response = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
            headers=headers,
            json=data,
            timeout=60
        )
        
        if response.status_code != 200:
            raise RuntimeError(f"ElevenLabs API error: {response.status_code} - {response.text}")
        
        # Save audio
        with open(output_path, 'wb') as f:
            f.write(response.content)
        
        # Generate word timestamps (approximate based on duration and word count)
        words = text.split()
        duration = self._get_audio_duration(output_path)
        word_timestamps = self._estimate_word_timestamps(words, duration, speed)
        
        return TTSResult(output_path, duration, word_timestamps, 'elevenlabs')
    
    def _macos_say_generate(
        self,
        text: str,
        output_path: str,
        voice_id: Optional[str],
        speed: float
    ) -> TTSResult:
        """Generate audio using macOS say command."""
        voice = voice_id or self.config.get('macos_say', {}).get('default_voice', 'Alex')
        
        # Build say command
        cmd = ['say', '-v', voice]
        
        # Adjust rate via speed factor (say uses -r for rate, words per minute)
        if speed != 1.0:
            base_rate = 175  # default WPM
            adjusted_rate = int(base_rate / speed)
            cmd.extend(['-r', str(adjusted_rate)])
        
        # Output to AIFF format first, then convert
        aiff_path = output_path.replace('.mp3', '.aiff').replace('.wav', '.aiff')
        if not aiff_path.endswith('.aiff'):
            aiff_path = output_path.rsplit('.', 1)[0] + '.aiff'
        
        cmd.extend(['-o', aiff_path, text])
        
        try:
            subprocess.run(cmd, check=True, timeout=120)
        except subprocess.TimeoutExpired:
            raise RuntimeError("macOS say command timed out")
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"macOS say failed: {e}")
        
        # Convert AIFF to WAV/MP3
        self._convert_audio(aiff_path, output_path)
        
        # Clean up AIFF
        if os.path.exists(aiff_path):
            os.remove(aiff_path)
        
        words = text.split()
        duration = self._get_audio_duration(output_path)
        word_timestamps = self._estimate_word_timestamps(words, duration, speed)
        
        return TTSResult(output_path, duration, word_timestamps, 'macos_say')
    
    def _google_tts_generate(
        self,
        text: str,
        output_path: str,
        voice_id: Optional[str],
        speed: float
    ) -> TTSResult:
        """Generate audio using Google Cloud TTS."""
        try:
            from google.cloud import texttospeech
        except ImportError:
            raise RuntimeError("google-cloud-texttospeech not installed")
        
        credentials = self.config.get('google_tts', {}).get('credentials_path')
        if credentials:
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials
        
        voice = voice_id or self.config['google_tts']['default_voice']
        
        # Parse voice name and language
        lang, voice_name = voice.split('-') if '-' in voice else ('en-US', voice)
        
        client = texttospeech.TextToSpeechClient()
        
        synthesis_input = texttospeech.SynthesisInput(text=text)
        
        # Map speed to speaking rate
        speaking_rate = speed  # Google TTS uses 0.25 to 4.0
        
        voice_config = texttospeech.VoiceSelectionParams(
            language_code=lang,
            name=voice,
        )
        
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=speaking_rate,
        )
        
        response = client.synthesize_speech(
            input=synthesis_input,
            voice=voice_config,
            audio_config=audio_config
        )
        
        # Save audio
        mp3_path = output_path.replace('.wav', '.mp3') if '.wav' in output_path else output_path
        with open(mp3_path, 'wb') as f:
            f.write(response.audio_content)
        
        # Convert to WAV if needed
        if output_path.endswith('.wav'):
            self._convert_audio(mp3_path, output_path)
            os.remove(mp3_path)
        else:
            os.rename(mp3_path, output_path)
        
        words = text.split()
        duration = self._get_audio_duration(output_path)
        word_timestamps = self._estimate_word_timestamps(words, duration, speed)
        
        return TTSResult(output_path, duration, word_timestamps, 'google_tts')
    
    def _estimate_word_timestamps(
        self,
        words: List[str],
        duration: float,
        speed: float
    ) -> List[WordTimestamp]:
        """Estimate word timestamps based on duration and word count."""
        if not words:
            return []
        
        # Adjusted duration accounting for speed
        effective_duration = duration  # already adjusted
        
        # Estimate time per word (approximate distribution)
        avg_word_duration = effective_duration / len(words)
        
        timestamps = []
        current_time = 0.0
        
        for word in words:
            # Vary word duration slightly for naturalness
            word_len = len(word)
            word_duration = avg_word_duration * (0.7 + 0.6 * (word_len / 10))
            word_duration = min(word_duration, effective_duration - current_time)
            
            timestamps.append(WordTimestamp(
                word=word,
                start_time=round(current_time, 3),
                end_time=round(current_time + word_duration, 3)
            ))
            current_time += word_duration
        
        # Ensure last word ends at duration
        if timestamps:
            timestamps[-1].end_time = effective_duration
        
        return timestamps
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """Get duration of audio file in seconds."""
        if audio_path.endswith('.mp3'):
            # Use ffprobe if available
            try:
                result = subprocess.run(
                    ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                     '-of', 'default=noprint_wrappers=1:nokey=1', audio_path],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                return float(result.stdout.strip())
            except Exception:
                # Fallback estimate: 150 words per minute
                return 0.0
        
        elif audio_path.endswith('.wav'):
            with wave.open(audio_path, 'rb') as w:
                frames = w.getnframes()
                rate = w.getframerate()
                return frames / float(rate)
        
        return 0.0
    
    def _convert_audio(self, input_path: str, output_path: str):
        """Convert audio between formats using ffmpeg."""
        if not os.path.exists(input_path):
            raise RuntimeError(f"Input file not found: {input_path}")
        
        output_ext = output_path.split('.')[-1].lower()
        codec_map = {
            'mp3': '-codec:a libmp3lame -q:a 2',
            'wav': '-codec:a pcm_s16le',
            'aiff': '-codec:a pcm_s16le'
        }
        
        codec = codec_map.get(output_ext, '')
        
        cmd = ['ffmpeg', '-y', '-i', input_path] + codec.split() + [output_path]
        cmd = [c for c in cmd if c]  # Remove empty strings
        
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=60)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"ffmpeg conversion failed: {e.stderr}")


def main():
    """CLI interface for TTS generator."""
    import argparse
    
    parser = argparse.ArgumentParser(description='TTS Generator with multi-provider support')
    parser.add_argument('text', help='Text to convert to speech')
    parser.add_argument('-o', '--output', required=True, help='Output audio file path')
    parser.add_argument('-p', '--provider', default='auto',
                        choices=['auto', 'elevenlabs', 'macos_say', 'google_tts'],
                        help='TTS provider to use')
    parser.add_argument('-v', '--voice', help='Voice ID for provider')
    parser.add_argument('-s', '--speed', type=float, default=1.0, help='Speech speed (1.0 = normal)')
    parser.add_argument('-c', '--config', help='Config file path')
    
    args = parser.parse_args()
    
    generator = TTSGenerator(args.config)
    
    try:
        result = generator.generate(
            text=args.text,
            output_path=args.output,
            provider=args.provider,
            voice_id=args.voice,
            speed=args.speed
        )
        
        print(f"Audio generated: {result.audio_path}")
        print(f"Duration: {result.duration:.2f}s")
        print(f"Provider: {result.provider}")
        print(f"Words: {len(result.word_timestamps)}")
        
        # Save timestamps to JSON
        timestamps_path = args.output.rsplit('.', 1)[0] + '_timestamps.json'
        with open(timestamps_path, 'w') as f:
            json.dump([
                {'word': w.word, 'start': w.start_time, 'end': w.end_time}
                for w in result.word_timestamps
            ], f, indent=2)
        print(f"Timestamps saved: {timestamps_path}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()