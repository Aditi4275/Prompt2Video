"""
Video Combiner Module
Combines multiple scene videos into a single cohesive video.
"""

import subprocess
import os
import tempfile
from pathlib import Path
from typing import List, Tuple, Optional


def combine_videos(video_paths: List[str], output_path: str, transition: str = "fade") -> Tuple[bool, str]:
    """
    Combine multiple videos into a single video.
    
    Args:
        video_paths: List of paths to video files to combine
        output_path: Path for the output combined video
        transition: Transition type ('none', 'fade', 'dissolve')
        
    Returns:
        Tuple of (success, message)
    """
    if not video_paths:
        return False, "No videos to combine"
    
    if len(video_paths) == 1:
        # Just copy the single video
        try:
            import shutil
            shutil.copy2(video_paths[0], output_path)
            return True, "Single video copied to output"
        except Exception as e:
            return False, f"Error copying video: {str(e)}"
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    
    try:
        if transition == "none":
            return _concat_simple(video_paths, output_path)
        else:
            return _concat_with_transition(video_paths, output_path, transition)
    except Exception as e:
        return False, f"Combine error: {str(e)}"


def _concat_simple(video_paths: List[str], output_path: str) -> Tuple[bool, str]:
    """Concatenate videos without transitions using ffmpeg concat demuxer."""
    # Create a temporary file list
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        for path in video_paths:
            # Escape single quotes in path
            escaped_path = path.replace("'", "'\\''")
            f.write(f"file '{escaped_path}'\n")
        list_file = f.name
    
    try:
        cmd = [
            'ffmpeg',
            '-y',  # Overwrite output
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file,
            '-c', 'copy',
            output_path
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        os.unlink(list_file)
        
        if result.returncode != 0:
            return False, f"FFmpeg error: {result.stderr}"
        
        return True, f"Successfully combined {len(video_paths)} videos"
        
    except subprocess.TimeoutExpired:
        os.unlink(list_file)
        return False, "Combine operation timed out"
    except FileNotFoundError:
        os.unlink(list_file)
        return False, "FFmpeg not found"


def _concat_with_transition(video_paths: List[str], output_path: str, transition: str = "fade") -> Tuple[bool, str]:
    """Concatenate videos with fade transitions between them."""
    # For simplicity, use xfade filter for transitions
    # This requires re-encoding
    
    transition_duration = 0.5  # Half second transition
    
    # Build complex filter for xfade
    n = len(video_paths)
    
    if n == 2:
        # Simple case: two videos
        filter_complex = f"[0:v][1:v]xfade=transition={transition}:duration={transition_duration}:offset=auto[v]"
        cmd = [
            'ffmpeg', '-y',
            '-i', video_paths[0],
            '-i', video_paths[1],
            '-filter_complex', filter_complex,
            '-map', '[v]',
            '-c:v', 'libx264',
            '-preset', 'fast',
            output_path
        ]
    else:
        # Multiple videos: chain xfade filters
        # This is more complex, fall back to simple concat for now
        return _concat_simple(video_paths, output_path)
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode != 0:
            # Fall back to simple concat if xfade fails
            return _concat_simple(video_paths, output_path)
        
        return True, f"Successfully combined {len(video_paths)} videos with transitions"
        
    except Exception:
        # Fall back to simple concat
        return _concat_simple(video_paths, output_path)


def get_video_duration(video_path: str) -> Optional[float]:
    """Get the duration of a video file in seconds."""
    try:
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            video_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            return float(result.stdout.strip())
        return None
        
    except Exception:
        return None


def get_total_duration(video_paths: List[str]) -> float:
    """Get the total duration of multiple videos."""
    total = 0.0
    for path in video_paths:
        duration = get_video_duration(path)
        if duration:
            total += duration
    return total
