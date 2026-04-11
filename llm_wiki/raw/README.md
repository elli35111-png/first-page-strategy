# TTS Pipeline - First Page Strategy

Complete text-to-speech pipeline for YouTube content generation. Converts scripts to audio with word-level timestamps, then combines with video.

## Overview

```
Input Script → TTS Generation → Audio with Timestamps → Combine with Video
```

## Directory Structure

```
tts_pipeline/
├── tts_generator.py        # Core TTS engine (ElevenLabs, macOS, Google TTS)
├── script_to_audio.py       # Script to audio conversion
├── video_audio_combiner.py  # Merge video + audio with ffmpeg
├── voice_configs.json       # Voice settings for all providers
├── sync_timestamps.py        # SRT subtitle generation
└── README.md               # This file
```

## Requirements

```bash
pip install requests google-cloud-texttospeech
```

### External Dependencies

- **ffmpeg** - Required for audio/video processing
- **ElevenLabs API key** - Set `ELEVENLABS_API_KEY` environment variable
- **Google Cloud credentials** - Set `GOOGLE_APPLICATION_CREDENTIALS` for Google TTS

## Quick Start

### 1. Generate TTS from Text

```bash
python tts_generator.py "Hello, welcome to the First Page Strategy" \
    -o output/audio.mp3 \
    -p elevenlabs \
    -s 1.0
```

### 2. Convert Script File to Audio

```bash
python script_to_audio.py script.txt \
    -o output/audio.mp3 \
    -s educational \
    --speed 1.0
```

### 3. Combine Video + Audio

```bash
python video_audio_combiner.py video.mp4 audio.mp3 \
    -o final_video.mp4
```

### 4. Generate Subtitles (SRT)

```bash
python sync_timestamps.py audio_timestamps.json \
    -o subtitles.srt \
    -w 6
```

## Components

### tts_generator.py

Core TTS engine supporting multiple providers:

| Provider | Description | Cost |
|----------|-------------|------|
| `elevenlabs` | AI voice synthesis, natural quality | API key required |
| `macos_say` | Built-in macOS speech | Free (Mac only) |
| `google_tts` | Google Cloud TTS | Free tier available |
| `auto` | Automatically select best available | Depends on system |

**Key Features:**
- Word-level timestamps for subtitle sync
- Adjustable speech speed (0.5 - 2.0x)
- Multiple voice styles
- Audio format conversion (MP3, WAV, AIFF)

**Usage:**
```python
from tts_generator import TTSGenerator

generator = TTSGenerator('voice_configs.json')
result = generator.generate(
    text="Your script here",
    output_path="output.mp3",
    provider="elevenlabs",
    voice_id="21m00Tcm4TlvDq8ikWAM",
    speed=1.0
)

print(f"Audio: {result.audio_path}")
print(f"Duration: {result.duration:.2f}s")
print(f"Words: {len(result.word_timestamps)}")
```

### script_to_audio.py

Converts YouTube scripts to TTS audio with timing calculations.

**Features:**
- Estimates duration from word count (150 WPM default)
- Style presets: educational, energetic, calm
- Batch conversion support
- Automatic voice selection based on style

**Usage:**
```bash
# From text
python script_to_audio.py "Your script text here" \
    -o audio.mp3 \
    -s educational

# From file
python script_to_audio.py script.txt \
    -o audio.mp3 \
    -s energetic \
    --is-file
```

### video_audio_combiner.py

Merges video animation with TTS audio using ffmpeg.

**Features:**
- Auto-detects video/audio durations
- Pads short videos to match audio
- Adjusts video speed to match audio
- Batch processing support
- Audio offset and volume control

**Options:**
- `--pad` - Pad video to match audio duration (default: on)
- `--adjust-speed` - Scale video speed to match audio
- `--offset N` - Start audio N seconds into video
- `--volume N` - Set audio volume (0.0 - 2.0+)

**Usage:**
```bash
# Basic combine
python video_audio_combiner.py video.mp4 audio.mp3 -o final.mp4

# With offset and volume
python video_audio_combiner.py video.mp4 audio.mp3 -o final.mp4 \
    --offset 0.5 --volume 1.2

# Batch processing
python -c "
from video_audio_combiner import VideoAudioCombiner
combiner = VideoAudioCombiner()
pairs = [
    ('video1.mp4', 'audio1.mp3', 'output1.mp4'),
    ('video2.mp4', 'audio2.mp3', 'output2.mp4'),
]
combiner.combine_batch(pairs)
"
```

### sync_timestamps.py

Generates SRT subtitle files from word-level timestamps.

**Features:**
- Groups words into readable subtitle lines
- Respects punctuation for line breaks
- Configurable word count and duration limits
- Optional: burn subtitles into video

**Usage:**
```bash
# Generate SRT
python sync_timestamps.py timestamps.json -o subtitles.srt

# Generate and burn into video
python sync_timestamps.py timestamps.json -o subtitles.srt \
    --burn output_with_subs.mp4 \
    --video input_video.mp4
```

### voice_configs.json

Voice configurations for all TTS providers:

```json
{
  "elevenlabs": {
    "voices": {
      "educational": "21m00Tcm4TlvDq8ikWAM",
      "energetic": "pFZP5JQG7iTOj0aE1LJ2",
      "calm": "EXAV3Qu5zXaFcPBy9uY8"
    }
  },
  "macos_say": {
    "voices": {
      "educational": "Alex",
      "energetic": "Samantha",
      "calm": "Victoria"
    }
  },
  "google_tts": {
    "voices": {
      "educational": "en-US-Neural2-F",
      "energetic": "en-US-Neural2-D",
      "calm": "en-US-Standard-F"
    }
  }
}
```

## Complete Workflow

### Full Pipeline Example

```python
#!/usr/bin/env python3
"""Complete TTS pipeline example."""
import os
from tts_generator import TTSGenerator
from sync_timestamps import SubtitleGenerator

# 1. Generate TTS audio with timestamps
print("Step 1: Generating TTS audio...")
tts = TTSGenerator('voice_configs.json')
result = tts.generate(
    text="Welcome to First Page Strategy. Today we'll learn how to rank on Google's first page.",
    output_path="output/audio.mp3",
    provider="auto",
    voice_id=None,
    speed=1.0
)
print(f"  Audio saved: {result.audio_path}")
print(f"  Duration: {result.duration:.2f}s")

# 2. Save timestamps for subtitle generation
import json
timestamps_path = "output/audio_timestamps.json"
with open(timestamps_path, 'w') as f:
    json.dump([
        {'word': w.word, 'start': w.start_time, 'end': w.end_time}
        for w in result.word_timestamps
    ], f, indent=2)

# 3. Generate SRT subtitles
print("\nStep 2: Generating subtitles...")
gen = SubtitleGenerator()
gen.generate_from_file(timestamps_path, "output/subtitles.srt")
print(f"  Subtitles saved: output/subtitles.srt")

# 4. Combine video + audio
print("\nStep 3: Combining video and audio...")
from video_audio_combiner import VideoAudioCombiner

combiner = VideoAudioCombiner()
combiner.combine(
    video_path="output/animation.mp4",
    audio_path=result.audio_path,
    output_path="output/final_video.mp4"
)
print(f"  Final video: output/final_video.mp4")
```

### Command Line Full Pipeline

```bash
# Step 1: Generate audio
python script_to_audio.py "Your script here" -o output/audio.mp3 -s educational

# Step 2: Generate subtitles  
python sync_timestamps.py output/audio_timestamps.json -o output/subtitles.srt

# Step 3: Combine video with audio
python video_audio_combiner.py output/animation.mp4 output/audio.mp3 -o output/final.mp4

# Step 4 (optional): Burn subtitles into video
python sync_timestamps.py output/audio_timestamps.json -o output/subtitles.srt \
    --burn output/final_with_subs.mp4 --video output/final.mp4
```

## Environment Variables

| Variable | Description | Required For |
|----------|-------------|--------------|
| `ELEVENLABS_API_KEY` | ElevenLabs API key | ElevenLabs TTS |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to Google JSON credentials | Google Cloud TTS |

## Word Count to Duration Estimate

| Words | Est. Duration (150 WPM) |
|-------|------------------------|
| 100 | ~40 seconds |
| 250 | ~1.7 minutes |
| 500 | ~3.3 minutes |
| 750 | ~5 minutes |
| 1000 | ~6.7 minutes |

## Troubleshooting

### "No TTS provider available"
- Set `ELEVENLABS_API_KEY` environment variable, or
- Use macOS, or
- Configure Google Cloud credentials

### "ffmpeg not found"
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows (with Chocolatey)
choco install ffmpeg
```

### Audio/Video duration mismatch
The combiner will pad short videos automatically. Use `--adjust-speed` to scale video to match audio duration instead.

## License

Internal use - First Page Strategy content system.