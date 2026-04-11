#!/usr/bin/env python3
"""
Video Audio Combiner - Merges animation video with TTS audio.
Uses ffmpeg to combine video and audio, handling duration mismatches.
"""

import os
import sys
import json
import subprocess
import argparse
from pathlib import Path
from typing import Optional, List, Tuple


class VideoAudioCombiner:
    """Combines video and audio files using ffmpeg."""
    
    def __init__(self, ffmpeg_path: str = 'ffmpeg'):
        """Initialize with path to ffmpeg binary."""
        self.ffmpeg = ffmpeg_path
    
    def get_duration(self, file_path: str) -> float:
        """Get duration of media file in seconds using ffprobe."""
        try:
            result = subprocess.run(
                [
                    'ffprobe', '-v', 'error',
                    '-show_entries', 'format=duration',
                    '-of', 'default=noprint_wrappers=1:nokey=1',
                    file_path
                ],
                capture_output=True,
                text=True,
                timeout=30
            )
            return float(result.stdout.strip())
        except Exception as e:
            raise RuntimeError(f"Could not get duration of {file_path}: {e}")
    
    def get_video_info(self, video_path: str) -> dict:
        """Get video stream information."""
        try:
            result = subprocess.run(
                [
                    'ffprobe', '-v', 'error',
                    '-show_entries', 'stream=width,height,r_frame_rate',
                    '-of', 'json',
                    video_path
                ],
                capture_output=True,
                text=True,
                timeout=30
            )
            info = json.loads(result.stdout)
            streams = info.get('streams', [{}])
            return streams[0] if streams else {}
        except Exception:
            return {}
    
    def combine(
        self,
        video_path: str,
        audio_path: str,
        output_path: str,
        pad_video: bool = True,
        adjust_speed: bool = False
    ) -> dict:
        """
        Combine video and audio into output file.
        
        Args:
            video_path: Path to input video file
            audio_path: Path to input audio file
            output_path: Path for output combined file
            pad_video: If True, pad video to match audio duration
            adjust_speed: If True, adjust video speed to match audio
            
        Returns:
            dict with output info (duration, video_info)
        """
        # Validate inputs
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found: {video_path}")
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio not found: {audio_path}")
        
        # Get durations
        video_duration = self.get_duration(video_path)
        audio_duration = self.get_duration(audio_path)
        
        print(f"Video duration: {video_duration:.2f}s")
        print(f"Audio duration: {audio_duration:.2f}s")
        
        # Build ffmpeg command
        if adjust_speed:
            cmd = self._build_speed_adjust_cmd(video_path, audio_path, output_path)
        else:
            cmd = self._build_pad_trim_cmd(video_path, audio_path, output_path, pad_video)
        
        print(f"Running: {' '.join(cmd)}")
        
        # Execute ffmpeg
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {result.stderr}")
        
        # Verify output
        if os.path.exists(output_path):
            output_duration = self.get_duration(output_path)
            video_info = self.get_video_info(output_path)
            
            return {
                'output_path': output_path,
                'duration': output_duration,
                'video_info': video_info,
                'video_original': video_duration,
                'audio_original': audio_duration
            }
        else:
            raise RuntimeError("Output file was not created")
    
    def _build_pad_trim_cmd(
        self,
        video_path: str,
        audio_path: str,
        output_path: str,
        pad_video: bool
    ) -> List[str]:
        """Build ffmpeg command for padding/trimming."""
        video_duration = self.get_duration(video_path)
        audio_duration = self.get_duration(audio_path)
        
        cmd = ['ffmpeg', '-y']
        
        if pad_video and audio_duration > video_duration:
            # Pad video with last frame to match audio
            pad_duration = audio_duration - video_duration
            fps = self.get_video_info(video_path).get('r_frame_rate', '30/1')
            
            cmd.extend([
                '-i', video_path,
                '-f', 'lavfi', '-i', f'anullsrc=r={fps.split("/")[0]}:cl=stereo',
                '-f', 'lavfi', '-i', f'color=c=0x000000:s=1x1:d={pad_duration}',
                '-filter_complex', f'[0:v]fps={fps}[v];[v][1:v][2:v]concat=n=3:v=1:a=0[vout]',
                '-map', '[vout]', '-map', '0:a',
                '-c:v', 'libx264', '-preset', 'fast',
                '-t', str(audio_duration),
                output_path
            ])
        else:
            # Trim video to match audio
            cmd.extend([
                '-i', video_path,
                '-i', audio_path,
                '-c:v', 'libx264', '-preset', 'fast',
                '-c:a', 'aac',
                '-shortest',
                output_path
            ])
        
        return cmd
    
    def _build_speed_adjust_cmd(
        self,
        video_path: str,
        audio_path: str,
        output_path: str
    ) -> List[str]:
        """Build ffmpeg command to adjust video speed to match audio."""
        video_duration = self.get_duration(video_path)
        audio_duration = self.get_duration(audio_path)
        
        speed_factor = video_duration / audio_duration
        
        cmd = [
            'ffmpeg', '-y',
            '-i', video_path,
            '-i', audio_path,
            '-filter_complex', f'[0:v]setpts={1/speed_factor}*PTS[v]',
            '-map', '[v]', '-map', '1:a',
            '-c:v', 'libx264', '-preset', 'fast',
            '-c:a', 'aac',
            output_path
        ]
        
        return cmd
    
    def combine_batch(
        self,
        pairs: List[Tuple[str, str, str]],
        pad_video: bool = True
    ) -> List[dict]:
        """
        Combine multiple video/audio pairs.
        
        Args:
            pairs: List of (video_path, audio_path, output_path) tuples
            pad_video: Whether to pad short videos
            
        Returns:
            List of result dicts for each combine operation
        """
        results = []
        
        for video_path, audio_path, output_path in pairs:
            try:
                result = self.combine(video_path, audio_path, output_path, pad_video)
                results.append(result)
                print(f"✓ Combined: {output_path} ({result['duration']:.1f}s)")
            except Exception as e:
                print(f"✗ Failed: {video_path} -> {output_path}: {e}")
                results.append({'error': str(e), 'video': video_path, 'audio': audio_path})
        
        return results
    
    def add_audio_to_video(
        self,
        video_path: str,
        audio_path: str,
        output_path: str,
        audio_offset: float = 0.0,
        audio_volume: float = 1.0
    ) -> dict:
        """
        Add audio to video with optional offset and volume adjustment.
        
        Args:
            video_path: Input video
            audio_path: Input audio
            output_path: Output path
            audio_offset: Start audio N seconds into video
            audio_volume: Audio volume (0.0 to 2.0+)
        """
        # Get durations
        video_duration = self.get_duration(video_path)
        audio_duration = self.get_duration(audio_path)
        
        cmd = [
            'ffmpeg', '-y',
            '-i', video_path,
            '-i', audio_path,
            '-filter_complex',
            f'[1:a]volume={audio_volume},adelay={int(audio_offset*1000)}|{int(audio_offset*1000)}[a]',
            '-map', '0:v', '-map', '[a]',
            '-c:v', 'copy',
            '-c:a', 'aac',
            '-shortest',
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {result.stderr}")
        
        return {
            'output_path': output_path,
            'duration': self.get_duration(output_path)
        }


def main():
    """CLI interface for video/audio combining."""
    parser = argparse.ArgumentParser(description='Combine video and audio with ffmpeg')
    parser.add_argument('video', help='Input video file')
    parser.add_argument('audio', help='Input audio file')
    parser.add_argument('-o', '--output', required=True, help='Output file path')
    parser.add_argument('--pad', action='store_true', default=True,
                        help='Pad video to match audio duration')
    parser.add_argument('--adjust-speed', action='store_true',
                        help='Adjust video speed to match audio')
    parser.add_argument('--offset', type=float, default=0.0,
                        help='Audio start offset in seconds')
    parser.add_argument('--volume', type=float, default=1.0,
                        help='Audio volume multiplier')
    
    args = parser.parse_args()
    
    combiner = VideoAudioCombiner()
    
    try:
        if args.offset > 0 or args.volume != 1.0:
            result = combiner.add_audio_to_video(
                args.video, args.audio, args.output,
                audio_offset=args.offset, audio_volume=args.volume
            )
        else:
            result = combiner.combine(
                args.video, args.audio, args.output,
                pad_video=args.pad,
                adjust_speed=args.adjust_speed
            )
        
        print(f"✓ Combined successfully:")
        print(f"  Output: {result['output_path']}")
        print(f"  Duration: {result.get('duration', 'unknown')}s")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()