#!/usr/bin/env python3
"""
Batch TTS Generator - Generate audio for multiple scripts using ElevenLabs API.
Reads all scripts from test_scripts/ folder and generates TTS audio.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from tts_generator import TTSGenerator


# Configuration
ELEVENLABS_API_KEY = "sk_65e1fdcd9735e134e0b794a026547828eb9702d241568fa5"
VOICE_ID = "21m00Tcm4TlvDq8ikWAM"

# Paths
SCRIPT_DIR = Path(__file__).parent / "test_scripts"
OUTPUT_DIR = Path(__file__).parent / "test_output" / "audio"
MANIFEST_PATH = Path(__file__).parent / "test_output" / "batch_manifest.json"


def ensure_output_dir():
    """Create output directory if it doesn't exist."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Output directory: {OUTPUT_DIR}")


def read_script(script_path: Path) -> str:
    """Read script content from file."""
    with open(script_path, 'r', encoding='utf-8') as f:
        return f.read().strip()


def get_script_files():
    """Get all script files from the scripts directory."""
    if not SCRIPT_DIR.exists():
        raise FileNotFoundError(f"Script directory not found: {SCRIPT_DIR}")
    
    scripts = list(SCRIPT_DIR.glob("*.txt"))
    print(f"Found {len(scripts)} script(s) in {SCRIPT_DIR}")
    for s in scripts:
        print(f"  - {s.name}")
    return scripts


def generate_audio_batch():
    """Generate TTS audio for all scripts."""
    ensure_output_dir()
    script_files = get_script_files()
    
    # Initialize TTS generator with config
    config = {
        'elevenlabs': {
            'api_key': ELEVENLABS_API_KEY,
            'default_voice': VOICE_ID
        }
    }
    
    # Create a temporary config file
    import tempfile
    config_path = None
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config, f)
        config_path = f.name
    
    try:
        generator = TTSGenerator(config_path)
    finally:
        if config_path and os.path.exists(config_path):
            os.unlink(config_path)
    
    results = []
    errors = []
    
    for script_path in script_files:
        script_name = script_path.stem  # filename without extension
        output_path = OUTPUT_DIR / f"{script_name}.mp3"
        
        print(f"\n{'='*60}")
        print(f"Processing: {script_path.name}")
        print(f"Output: {output_path}")
        
        try:
            # Read script content
            text = read_script(script_path)
            if not text:
                print(f"  WARNING: Empty script, skipping")
                errors.append({
                    'script': script_path.name,
                    'error': 'Empty script file'
                })
                continue
            
            word_count = len(text.split())
            print(f"  Text length: {word_count} words")
            
            # Generate TTS
            result = generator.generate(
                text=text,
                output_path=str(output_path),
                provider='elevenlabs',
                voice_id=VOICE_ID,
                speed=1.0
            )
            
            # Verify file was created
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"  SUCCESS: Generated {output_path}")
                print(f"  File size: {file_size:,} bytes")
                print(f"  Duration: {result.duration:.2f}s")
                
                results.append({
                    'script': script_path.name,
                    'audio_file': str(output_path),
                    'duration': result.duration,
                    'word_count': word_count,
                    'file_size': file_size,
                    'status': 'success'
                })
            else:
                print(f"  ERROR: File was not created")
                errors.append({
                    'script': script_path.name,
                    'error': 'File not created'
                })
                
        except Exception as e:
            print(f"  ERROR: {str(e)}")
            errors.append({
                'script': script_path.name,
                'error': str(e)
            })
    
    return results, errors


def create_manifest(results, errors):
    """Create a manifest JSON file with all generated files."""
    manifest = {
        'generated_at': datetime.now().isoformat(),
        'api_key_provided': bool(ELEVENLABS_API_KEY),
        'voice_id': VOICE_ID,
        'total_scripts': len(results) + len(errors),
        'successful': len(results),
        'failed': len(errors),
        'results': results,
        'errors': errors
    }
    
    with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"\n{'='*60}")
    print(f"Manifest saved: {MANIFEST_PATH}")
    return manifest


def verify_output_files(results):
    """Verify all output files exist and are valid."""
    print(f"\n{'='*60}")
    print("VERIFICATION:")
    
    all_verified = True
    for result in results:
        audio_path = result['audio_file']
        if os.path.exists(audio_path):
            size = os.path.getsize(audio_path)
            if size > 0:
                print(f"  ✓ {result['script']} -> {size:,} bytes")
            else:
                print(f"  ✗ {result['script']} -> EMPTY FILE")
                all_verified = False
        else:
            print(f"  ✗ {result['script']} -> FILE NOT FOUND")
            all_verified = False
    
    return all_verified


def main():
    """Main entry point for batch TTS generation."""
    print("="*60)
    print("BATCH TTS GENERATOR")
    print("="*60)
    print(f"ElevenLabs API: {'Configured' if ELEVENLABS_API_KEY else 'MISSING'}")
    print(f"Voice ID: {VOICE_ID}")
    print(f"Scripts folder: {SCRIPT_DIR}")
    print(f"Output folder: {OUTPUT_DIR}")
    print()
    
    try:
        results, errors = generate_audio_batch()
        manifest = create_manifest(results, errors)
        verified = verify_output_files(results)
        
        print(f"\n{'='*60}")
        print("SUMMARY:")
        print(f"  Total scripts: {manifest['total_scripts']}")
        print(f"  Successful: {manifest['successful']}")
        print(f"  Failed: {manifest['failed']}")
        print(f"  All verified: {verified}")
        
        if errors:
            print("\nERRORS:")
            for err in errors:
                print(f"  - {err['script']}: {err['error']}")
        
        return 0 if verified and not errors else 1
        
    except Exception as e:
        print(f"\nFATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())