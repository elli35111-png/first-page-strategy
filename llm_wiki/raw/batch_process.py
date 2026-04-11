#!/usr/bin/env python3
"""
batch_process.py - Batch Process Multiple Scripts
=================================================
Process multiple scripts through the TTS pipeline in batch mode.

Can run WITHOUT ElevenLabs API using macOS 'say' command as fallback.

Usage:
    python batch_process.py                           # Process all in test_scripts/
    python batch_process.py --dir /path/to/scripts    # Custom scripts directory
    python batch_process.py --list script1.txt script2.txt  # Specific files
"""

import os
import sys
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime
from typing import List

# Configuration
TTS_DIR = Path.home() / "first_page_strategy" / "tts_pipeline"
TEST_SCRIPTS_DIR = TTS_DIR / "test_scripts"
OUTPUT_DIR = Path.home() / "first_page_strategy" / "tts_pipeline" / "batch_output"

# ElevenLabs config (optional)
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY", "")


def setup_output_dirs(output_dir: Path):
    """Create output directories."""
    audio_dir = output_dir / "audio"
    video_dir = output_dir / "video"
    audio_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)
    return audio_dir, video_dir


def clean_script_text(text: str) -> str:
    """Remove script markers and clean text for TTS."""
    import re
    lines = text.split("\n")
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        if line.startswith("[") or line.startswith("---") or line.startswith("==="):
            continue
        if line == "END":
            continue
        if not line:
            continue
        line = re.sub(r'\([^)]*\)', '', line)
        cleaned_lines.append(line)
    
    return " ".join(cleaned_lines)


def generate_audio_say(text: str, output_path: Path, voice: str = "Alex") -> bool:
    """Generate audio using macOS 'say' command."""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(text)
            temp_path = f.name
        
        result = subprocess.run(
            ["say", "-v", voice, "-f", temp_path, "-o", str(output_path)],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        os.unlink(temp_path)
        return result.returncode == 0
        
    except Exception:
        return False


def generate_audio_elevenlabs(text: str, output_path: Path, voice_id: str = "21m00Tcm4TlvDq8ikHAm") -> bool:
    """Generate audio using ElevenLabs API."""
    if not ELEVENLABS_API_KEY:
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
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}
        }
        
        response = requests.post(url, json=data, headers=headers, timeout=60)
        
        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                f.write(response.content)
            return True
        return False
        
    except Exception:
        return False


def generate_audio(text: str, output_path: Path, voice: str = "Alex") -> bool:
    """Generate audio, trying ElevenLabs first then falling back to say."""
    output_path = Path(output_path)
    
    if ELEVENLABS_API_KEY:
        if generate_audio_elevenlabs(text, output_path):
            return True
    
    return generate_audio_say(text, output_path, voice)


def create_placeholder_video(audio_path: Path, video_path: Path, audio_dir: Path, video_dir: Path) -> bool:
    """Create a placeholder video from audio."""
    video_path = Path(video_path)
    
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Just copy audio as placeholder
        import shutil
        audio_copy = audio_dir / f"{video_path.stem}.mp3"
        shutil.copy(audio_path, audio_copy)
        return True
    
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
            capture_output=True,
            text=True
        )
        duration = float(result.stdout.strip()) if result.stdout.strip() else 5
        
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", f"color=c=blue:s=1280x720:d={duration}",
            "-i", str(audio_path),
            "-c:v", "libx264", "-preset", "ultrafast",
            "-c:a", "aac", "-shortest",
            "-pix_fmt", "yuv420p",
            str(video_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True, timeout=120)
        return result.returncode == 0
        
    except Exception:
        return False


def process_single_script(script_path: Path, voice: str, create_video: bool, 
                          audio_dir: Path, video_dir: Path) -> dict:
    """Process a single script through the pipeline."""
    script_path = Path(script_path)
    results = {
        "script": str(script_path),
        "success": False,
        "audio_file": None,
        "video_file": None,
        "duration_estimate": None,
        "error": None
    }
    
    try:
        with open(script_path, 'r') as f:
            raw_script = f.read()
        
        cleaned_text = clean_script_text(raw_script)
        
        if not cleaned_text.strip():
            raise ValueError("Empty script")
        
        # Estimate duration (150 words/min)
        word_count = len(cleaned_text.split())
        duration_min = max(1, word_count / 150)
        results["duration_estimate"] = f"{duration_min:.1f} minutes ({word_count} words)"
        
        # Generate audio
        timestamp = datetime.now().strftime('%H%M%S')
        audio_name = f"{script_path.stem}_{timestamp}_audio.aiff"
        audio_path = audio_dir / audio_name
        
        if generate_audio(cleaned_text, audio_path, voice):
            results["audio_file"] = str(audio_path)
        else:
            raise ValueError("Audio generation failed")
        
        # Generate video
        if create_video:
            video_name = f"{script_path.stem}_{timestamp}_video.mp4"
            video_path = video_dir / video_name
            
            if create_placeholder_video(audio_path, video_path, audio_dir, video_dir):
                results["video_file"] = str(video_path)
        
        results["success"] = True
        
    except Exception as e:
        results["error"] = str(e)
    
    return results


def find_scripts(paths: List[str], scripts_dir: Path) -> List[Path]:
    """Find script files from provided paths or directory."""
    scripts = []
    
    for path in paths:
        p = Path(path)
        if p.is_file():
            scripts.append(p)
        elif p.is_dir():
            scripts.extend(p.glob("*.txt"))
        else:
            # Try relative to scripts_dir
            alt = scripts_dir / path
            if alt.is_file():
                scripts.append(alt)
    
    return scripts


def process_batch(scripts: List[Path], voice: str, create_video: bool, 
                 verbose: bool, output_dir: Path) -> dict:
    """Process multiple scripts in batch."""
    audio_dir, video_dir = setup_output_dirs(output_dir)
    
    print(f"\n📦 Batch Processing: {len(scripts)} scripts")
    print(f"   🎤 Voice: {voice}")
    print(f"   🎬 Create video: {create_video}")
    print(f"   📁 Output: {output_dir}")
    
    results = {
        "timestamp": datetime.now().isoformat(),
        "voice": voice,
        "total": len(scripts),
        "successful": 0,
        "failed": 0,
        "details": []
    }
    
    for i, script_path in enumerate(scripts, 1):
        print(f"\n[{i}/{len(scripts)}] Processing: {script_path.name}...")
        
        result = process_single_script(script_path, voice, create_video, audio_dir, video_dir)
        results["details"].append(result)
        
        if result["success"]:
            results["successful"] += 1
            print(f"   ✅ Done ({result.get('duration_estimate', 'unknown')})")
            if verbose:
                if result["audio_file"]:
                    print(f"      Audio: {result['audio_file']}")
                if result["video_file"]:
                    print(f"      Video: {result['video_file']}")
        else:
            results["failed"] += 1
            print(f"   ❌ Failed: {result.get('error', 'unknown error')}")
    
    return results


def generate_manifest(results: dict, output_dir: Path) -> dict:
    """Generate a batch processing manifest file."""
    manifest = {
        "generated": results["timestamp"],
        "summary": {
            "total": results["total"],
            "successful": results["successful"],
            "failed": results["failed"],
            "success_rate": f"{(results['successful']/results['total']*100):.1f}%"
        },
        "files": []
    }
    
    for detail in results["details"]:
        manifest["files"].append({
            "script": Path(detail["script"]).name,
            "success": detail["success"],
            "audio": Path(detail["audio_file"]).name if detail["audio_file"] else None,
            "video": Path(detail["video_file"]).name if detail["video_file"] else None,
            "duration": detail.get("duration_estimate"),
            "error": detail.get("error")
        })
    
    manifest_path = output_dir / f"batch_manifest_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)
    
    return manifest


def main():
    parser = argparse.ArgumentParser(
        description="Batch process scripts through TTS pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python batch_process.py                          Process all test scripts
  python batch_process.py --dir ./my_scripts       Custom scripts directory
  python batch_process.py script1.txt script2.txt  Specific files
  python batch_process.py --voice Samantha         Use different voice
  python batch_process.py --no-video                Audio only (skip video)

Environment:
  ELEVENLABS_API_KEY   Set for ElevenLabs TTS (optional)
        """
    )
    parser.add_argument("paths", nargs="*", default=[], 
                        help="Script files or directories to process")
    parser.add_argument("--dir", "-d", type=Path, default=TEST_SCRIPTS_DIR,
                        help=f"Scripts directory (default: {TEST_SCRIPTS_DIR})")
    parser.add_argument("--voice", "-v", default="Alex",
                        help="macOS voice to use (default: Alex)")
    parser.add_argument("--no-video", action="store_true",
                        help="Skip video generation (audio only)")
    parser.add_argument("--output", "-o", type=Path, default=None,
                        help="Output directory (default: <tts_pipeline>/batch_output)")
    parser.add_argument("--verbose", action="store_true",
                        help="Show detailed output")
    parser.add_argument("--manifest", action="store_true", default=True,
                        help="Generate manifest file (default: True)")
    
    args = parser.parse_args()
    
    # Determine output directory
    if args.output is not None:
        output_dir = args.output
    else:
        output_dir = OUTPUT_DIR
    
    print("""
╔════════════════════════════════════════════════════════════════╗
║        BATCH PROCESS - TTS Pipeline (First Page Strategy)      ║
╠════════════════════════════════════════════════════════════════╣
    """)
    
    if ELEVENLABS_API_KEY:
        print("║  🔑 ElevenLabs API: Configured                               ║")
    else:
        print("║  🔑 TTS Engine: macOS 'say' (fallback mode)                  ║")
    
    print("""║                                                                ║
║  Ready to process scripts in batch!                           ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    # Find scripts to process
    if args.paths:
        scripts = find_scripts(args.paths, args.dir)
    else:
        scripts = list(args.dir.glob("*.txt"))
    
    if not scripts:
        print(f"❌ No scripts found!")
        print(f"   Checked: {args.dir}")
        sys.exit(1)
    
    print(f"📜 Found {len(scripts)} script(s)")
    
    # Process batch
    results = process_batch(scripts, args.voice, not args.no_video, args.verbose, output_dir)
    
    # Summary
    print("\n" + "=" * 60)
    print("BATCH SUMMARY")
    print("=" * 60)
    print(f"\n✅ Successful: {results['successful']}/{results['total']}")
    print(f"❌ Failed: {results['failed']}/{results['total']}")
    
    if results['failed'] > 0:
        print("\n⚠️  Failed scripts:")
        for detail in results["details"]:
            if not detail["success"]:
                print(f"   - {Path(detail['script']).name}: {detail.get('error')}")
    
    # Generate manifest
    if args.manifest:
        manifest = generate_manifest(results, output_dir)
        print(f"\n📄 Manifest: {output_dir}/batch_manifest_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    
    print(f"\n📁 Output directory: {output_dir}")
    
    sys.exit(0 if results['failed'] == 0 else 1)


if __name__ == "__main__":
    main()
