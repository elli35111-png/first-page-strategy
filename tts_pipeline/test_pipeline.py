#!/usr/bin/env python3
"""
test_pipeline.py - Test the TTS Pipeline
=======================================
Demonstrates the complete TTS workflow: script -> audio -> video.

Can run WITHOUT ElevenLabs API using macOS 'say' command as fallback.
With API key set, uses ElevenLabs for higher quality voice.

Usage:
    python test_pipeline.py                    # Test all sample scripts
    python test_pipeline.py calculus           # Test specific script
"""

import os
import sys
import json
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime

# Configuration
TTS_DIR = Path.home() / "first_page_strategy" / "tts_pipeline"
TEST_SCRIPTS_DIR = TTS_DIR / "test_scripts"
OUTPUT_DIR = TTS_DIR / "test_output"
AUDIO_DIR = OUTPUT_DIR / "audio"
VIDEO_DIR = OUTPUT_DIR / "video"

# ElevenLabs config (optional)
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY", "")


def setup_output_dirs():
    """Create output directories."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    AUDIO_DIR.mkdir(exist_ok=True)
    VIDEO_DIR.mkdir(exist_ok=True)
    print(f"📁 Output directory: {OUTPUT_DIR}")


def clean_script_text(text: str) -> str:
    """Remove script markers and clean text for TTS."""
    lines = text.split("\n")
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        # Skip script markers
        if line.startswith("[") or line.startswith("---") or line.startswith("==="):
            continue
        if line == "END":
            continue
        if not line:
            continue
        # Remove timing markers like (5 seconds)
        import re
        line = re.sub(r'\([^)]*\)', '', line)
        cleaned_lines.append(line)
    
    return " ".join(cleaned_lines)


def generate_audio_say(text: str, output_path: Path, voice: str = "Alex") -> bool:
    """
    Generate audio using macOS 'say' command (fallback, no API needed).
    
    Args:
        text: Text to speak
        output_path: Where to save the audio file
        voice: Voice name to use
    
    Returns:
        True if successful
    """
    try:
        # Create a temporary file with the text
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(text)
            temp_path = f.name
        
        # Use say command to generate audio
        result = subprocess.run(
            ["say", "-v", voice, "-f", temp_path, "-o", str(output_path)],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        os.unlink(temp_path)
        
        if result.returncode == 0:
            print(f"   ✅ Generated audio with say: {voice}")
            return True
        else:
            print(f"   ❌ say command failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"   ❌ say command timed out")
        return False
    except Exception as e:
        print(f"   ❌ say command error: {e}")
        return False


def generate_audio_elevenlabs(text: str, output_path: Path, voice_id: str = "21m00Tcm4TlvDq8ikHAm") -> bool:
    """
    Generate audio using ElevenLabs API.
    
    Args:
        text: Text to speak
        output_path: Where to save the audio file
        voice_id: ElevenLabs voice ID
    
    Returns:
        True if successful
    """
    if not ELEVENLABS_API_KEY:
        print("   ⚠️  ELEVENLABS_API_KEY not set, falling back to say")
        return False
    
    try:
        import requests
        
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": ELEVENLABS_API_KEY
        }
        data = {
            "text": text,
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.8
            }
        }
        
        response = requests.post(url, json=data, headers=headers, timeout=60)
        
        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                f.write(response.content)
            print(f"   ✅ Generated audio with ElevenLabs")
            return True
        else:
            print(f"   ❌ ElevenLabs error: {response.status_code} - {response.text}")
            return False
            
    except ImportError:
        print("   ⚠️  requests library not available")
        return False
    except Exception as e:
        print(f"   ❌ ElevenLabs error: {e}")
        return False


def generate_audio(text: str, output_path: Path, voice: str = "Alex") -> bool:
    """
    Generate audio, trying ElevenLabs first then falling back to say.
    
    Args:
        text: Text to speak
        output_path: Where to save the audio file
        voice: Voice name for say command
    
    Returns:
        True if successful
    """
    output_path = Path(output_path)
    
    # Try ElevenLabs first if API key is available
    if ELEVENLABS_API_KEY:
        if generate_audio_elevenlabs(text, output_path):
            return True
        print("   ↩️ Falling back to macOS say...")
    
    # Fall back to macOS say
    return generate_audio_say(text, output_path, voice)


def create_placeholder_video(audio_path: Path, output_path: Path) -> bool:
    """
    Create a placeholder video by combining audio with a solid color frame.
    Uses ffmpeg if available, otherwise creates a note about manual creation.
    
    Args:
        audio_path: Path to the audio file
        output_path: Where to save the video
    
    Returns:
        True if successful
    """
    output_path = Path(output_path)
    
    # Check if ffmpeg is available
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("   ⚠️  ffmpeg not found - creating audio-only placeholder")
        # Just copy audio as placeholder
        import shutil
        shutil.copy(audio_path, output_path.with_suffix('.mp3'))
        print(f"   📝 Audio saved to: {output_path.with_suffix('.mp3')}")
        return True
    
    try:
        # Get audio duration
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", 
             "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
            capture_output=True,
            text=True
        )
        duration = float(result.stdout.strip()) if result.stdout.strip() else 5
        
        # Create video with audio
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", f"color=c=blue:s=1280x720:d={duration}",
            "-i", str(audio_path),
            "-c:v", "libx264", "-preset", "ultrafast",
            "-c:a", "aac", "-shortest",
            "-pix_fmt", "yuv420p",
            str(output_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print(f"   ✅ Generated placeholder video: {output_path.name}")
            return True
        else:
            print(f"   ❌ ffmpeg error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"   ❌ Video creation error: {e}")
        return False


def process_script(script_path: Path) -> dict:
    """
    Process a single script through the TTS pipeline.
    
    Args:
        script_path: Path to the script text file
    
    Returns:
        Dictionary with processing results
    """
    script_path = Path(script_path)
    results = {
        "script": script_path.name,
        "success": False,
        "audio_file": None,
        "video_file": None,
        "error": None
    }
    
    print(f"\n🔄 Processing: {script_path.name}")
    print("-" * 50)
    
    try:
        # Read and clean the script
        with open(script_path, 'r') as f:
            raw_script = f.read()
        
        cleaned_text = clean_script_text(raw_script)
        
        if not cleaned_text.strip():
            raise ValueError("Script is empty after cleaning")
        
        print(f"   📝 Script length: {len(cleaned_text)} characters")
        
        # Generate audio
        audio_name = script_path.stem + "_audio.aiff"
        audio_path = AUDIO_DIR / audio_name
        
        if generate_audio(cleaned_text, audio_path):
            results["audio_file"] = str(audio_path)
        else:
            raise ValueError("Audio generation failed")
        
        # Generate video
        video_name = script_path.stem + "_video.mp4"
        video_path = VIDEO_DIR / video_name
        
        if create_placeholder_video(audio_path, video_path):
            results["video_file"] = str(video_path)
        
        results["success"] = True
        print(f"   ✅ Pipeline completed successfully!")
        
    except Exception as e:
        results["error"] = str(e)
        print(f"   ❌ Pipeline error: {e}")
    
    return results


def run_tests():
    """Run tests on all sample scripts."""
    print("=" * 60)
    print("TTS PIPELINE TEST")
    print("=" * 60)
    print(f"\n⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📂 Scripts directory: {TEST_SCRIPTS_DIR}")
    print(f"🔑 ElevenLabs API: {'Configured' if ELEVENLABS_API_KEY else 'Not configured (using say fallback)'}")

    setup_output_dirs()
    
    # Find all test scripts
    script_files = list(TEST_SCRIPTS_DIR.glob("*.txt"))
    
    if not script_files:
        print(f"\n❌ No scripts found in {TEST_SCRIPTS_DIR}")
        return
    
    print(f"\n📜 Found {len(script_files)} test scripts:")
    for s in script_files:
        print(f"   - {s.name}")
    
    # Process each script
    results = []
    for script_path in sorted(script_files):
        result = process_script(script_path)
        results.append(result)
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    success_count = sum(1 for r in results if r["success"])
    print(f"\n✅ Passed: {success_count}/{len(results)}")
    
    for r in results:
        status = "✅" if r["success"] else "❌"
        print(f"   {status} {r['script']}")
        if r["audio_file"]:
            print(f"      🎧 Audio: {Path(r['audio_file']).name}")
        if r["video_file"]:
            print(f"      🎬 Video: {Path(r['video_file']).name}")
        if r["error"]:
            print(f"      ⚠️  Error: {r['error']}")
    
    # Save results
    results_file = OUTPUT_DIR / "test_results.json"
    with open(results_file, 'w') as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "elevenlabs_configured": bool(ELEVENLABS_API_KEY),
            "results": results
        }, f, indent=2)
    print(f"\n📄 Results saved to: {results_file}")
    
    return results


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════╗
║           TTS PIPELINE TEST - First Page Strategy             ║
╠════════════════════════════════════════════════════════════════╣
║                                                                ║
║  This script tests the Text-to-Speech pipeline:                ║
║                                                                ║
║  1. Reads script files (.txt)                                  ║
║  2. Cleans script markers and formatting                        ║
║  3. Generates audio using:                                    ║
║     • ElevenLabs (if API key set)                             ║
║     • macOS 'say' command (fallback)                           ║
║  4. Creates placeholder video (requires ffmpeg)                ║
║                                                                ║
║  Usage:                                                        ║
║    python test_pipeline.py                    # Test all        ║
║                                                                ║
║  Environment variables:                                        ║
║    ELEVENLABS_API_KEY=<key>   (optional)                       ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    results = run_tests()
    sys.exit(0 if all(r["success"] for r in results) else 1)
