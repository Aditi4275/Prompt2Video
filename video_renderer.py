"""
Video Renderer Module
Executes Manim code to render individual scene videos.
"""

import subprocess
import tempfile
import os
import shutil
from pathlib import Path
from typing import Optional, Tuple


def render_scene(manim_code: str, scene_name: str, output_dir: str, quality: str = "medium") -> Tuple[bool, str, Optional[str]]:
    """
    Render a Manim scene to video.
    
    Args:
        manim_code: The Manim Python code to execute
        scene_name: Name of the scene class to render
        output_dir: Directory to save the output video
        quality: Render quality ('low', 'medium', 'high')
        
    Returns:
        Tuple of (success, message, video_path)
    """
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    # Quality flags
    quality_flags = {
        'low': '-ql',      # 480p, 15fps
        'medium': '-qm',   # 720p, 30fps
        'high': '-qh'      # 1080p, 60fps
    }
    quality_flag = quality_flags.get(quality, '-qm')
    
    try:
        # Create a temporary file for the Manim code
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(manim_code)
            temp_file = f.name
        
        # Run Manim command
        cmd = [
            'manim',
            quality_flag,
            temp_file,
            scene_name,
            '--media_dir', output_dir,
            '--disable_caching'
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120  # 2 minute timeout
        )
        
        # Clean up temp file
        os.unlink(temp_file)
        
        if result.returncode != 0:
            return False, f"Manim error: {result.stderr}", None
        
        # Find the output video
        video_path = _find_output_video(output_dir, scene_name)
        
        if video_path:
            return True, "Render successful", video_path
        else:
            return False, "Video file not found after render", None
            
    except subprocess.TimeoutExpired:
        return False, "Render timed out (>120s)", None
    except FileNotFoundError:
        return False, "Manim not found. Please install: pip install manim", None
    except Exception as e:
        return False, f"Render error: {str(e)}", None


def _find_output_video(output_dir: str, scene_name: str) -> Optional[str]:
    """Find the rendered video file in the output directory."""
    # Manim outputs to media/videos/<filename>/<quality>/<scene_name>.mp4
    media_dir = Path(output_dir)
    
    # Search for the video file
    for mp4_file in media_dir.rglob(f"{scene_name}.mp4"):
        return str(mp4_file)
    
    # Also check for any mp4 file if exact match not found
    for mp4_file in media_dir.rglob("*.mp4"):
        if scene_name.lower() in mp4_file.name.lower():
            return str(mp4_file)
    
    return None


def check_manim_installed() -> Tuple[bool, str]:
    """Check if Manim is installed and working."""
    try:
        result = subprocess.run(
            ['manim', '--version'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            version = result.stdout.strip()
            return True, f"Manim installed: {version}"
        else:
            return False, "Manim found but returned error"
    except FileNotFoundError:
        return False, "Manim not found. Install with: pip install manim"
    except Exception as e:
        return False, f"Error checking Manim: {str(e)}"


def check_ffmpeg_installed() -> Tuple[bool, str]:
    """Check if ffmpeg is installed."""
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            # Extract version from first line
            version = result.stdout.split('\n')[0]
            return True, f"FFmpeg installed: {version}"
        else:
            return False, "FFmpeg found but returned error"
    except FileNotFoundError:
        return False, "FFmpeg not found. Install via your package manager"
    except Exception as e:
        return False, f"Error checking FFmpeg: {str(e)}"
