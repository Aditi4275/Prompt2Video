"""
Scene Splitter Module
Intelligently splits user prompts into multiple animation scenes.
"""

import re
from typing import List, Dict


def split_prompt_into_scenes(prompt: str, max_scenes: int = 5) -> List[Dict]:
    """
    Split a user prompt into logical scenes for animation.
    
    Args:
        prompt: The user's text prompt describing what to animate
        max_scenes: Maximum number of scenes to generate
        
    Returns:
        List of scene dictionaries with title, description, and animation type
    """
    # Clean and normalize the prompt
    prompt = prompt.strip()
    
    # Try to split by natural delimiters
    scenes = []
    
    # Check for numbered lists (1. 2. 3. or 1) 2) 3))
    numbered_pattern = r'(?:\d+[\.\)]\s*)'
    if re.search(numbered_pattern, prompt):
        parts = re.split(numbered_pattern, prompt)
        parts = [p.strip() for p in parts if p.strip()]
    # Check for bullet points
    elif any(bullet in prompt for bullet in ['•', '-', '*']):
        parts = re.split(r'[•\-\*]\s*', prompt)
        parts = [p.strip() for p in parts if p.strip()]
    # Check for sentence-based splitting
    elif '.' in prompt:
        parts = [s.strip() for s in prompt.split('.') if s.strip()]
    else:
        # Single scene
        parts = [prompt]
    
    # Limit to max_scenes
    parts = parts[:max_scenes]
    
    # If we have too few, try to expand
    if len(parts) == 1 and len(prompt) > 100:
        # Split long text into chunks
        words = prompt.split()
        chunk_size = len(words) // 3
        if chunk_size > 0:
            parts = [
                ' '.join(words[:chunk_size]),
                ' '.join(words[chunk_size:2*chunk_size]),
                ' '.join(words[2*chunk_size:])
            ]
    
    # Create scene objects
    for i, part in enumerate(parts):
        scene = {
            'id': i + 1,
            'title': f"Scene {i + 1}",
            'description': part,
            'animation_type': _determine_animation_type(part),
            'duration': _estimate_duration(part)
        }
        scenes.append(scene)
    
    # Ensure minimum of 1 scene
    if not scenes:
        scenes = [{
            'id': 1,
            'title': 'Scene 1',
            'description': prompt or 'Introduction',
            'animation_type': 'text',
            'duration': 5
        }]
    
    return scenes


def _determine_animation_type(text: str) -> str:
    """Determine the best animation type based on content."""
    text_lower = text.lower()
    
    # Check for mathematical content
    if any(word in text_lower for word in ['equation', 'formula', 'math', 'calculate', '=', '+', '-', '*', '/']):
        return 'math'
    
    # Check for graph/chart content
    if any(word in text_lower for word in ['graph', 'chart', 'plot', 'data', 'statistics']):
        return 'graph'
    
    # Check for shape/geometry content
    if any(word in text_lower for word in ['circle', 'square', 'triangle', 'rectangle', 'shape', 'geometry']):
        return 'shapes'
    
    # Check for diagram/flow content
    if any(word in text_lower for word in ['flow', 'process', 'step', 'diagram', 'arrow']):
        return 'diagram'
    
    # Check for code content
    if any(word in text_lower for word in ['code', 'function', 'program', 'algorithm']):
        return 'code'
    
    # Default to text animation
    return 'text'


def _estimate_duration(text: str) -> int:
    """Estimate scene duration in seconds based on content length."""
    word_count = len(text.split())
    
    # Roughly 2-3 seconds per 10 words, minimum 4 seconds, maximum 10 seconds
    duration = max(4, min(10, (word_count // 10) * 3 + 4))
    return duration
