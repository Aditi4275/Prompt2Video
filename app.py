"""
Prompt-to-Video Generation App
A Streamlit application that converts text prompts into animated Manim videos.
"""

import streamlit as st
import os
import time
from pathlib import Path

from scene_splitter import split_prompt_into_scenes
from code_generator import generate_manim_code
from video_renderer import render_scene, check_manim_installed, check_ffmpeg_installed
from video_combiner import combine_videos, get_total_duration

# Configuration
MEDIA_DIR = Path(__file__).parent / "media"
OUTPUT_DIR = MEDIA_DIR / "output"

# Page config
st.set_page_config(
    page_title="Prompt to Video",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for premium look
st.markdown("""
<style>
    /* Dark theme with gradients */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }
    
    /* Main header */
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        color: #a0aec0;
        text-align: center;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    /* Cards */
    .scene-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .scene-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
    }
    
    .scene-title {
        color: #667eea;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    .scene-type {
        display: inline-block;
        background: linear-gradient(90deg, #667eea, #764ba2);
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        margin-bottom: 0.5rem;
    }
    
    /* Status indicators */
    .status-success {
        color: #48bb78;
    }
    
    .status-error {
        color: #fc8181;
    }
    
    .status-pending {
        color: #ecc94b;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        font-weight: 600;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Sidebar */
    .css-1d391kg {
        background: rgba(26, 26, 46, 0.95);
    }
    
    /* Code blocks */
    .stCodeBlock {
        background: rgba(0, 0, 0, 0.3) !important;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if 'scenes' not in st.session_state:
        st.session_state.scenes = []
    if 'generated_code' not in st.session_state:
        st.session_state.generated_code = {}
    if 'rendered_videos' not in st.session_state:
        st.session_state.rendered_videos = []
    if 'final_video' not in st.session_state:
        st.session_state.final_video = None
    if 'processing' not in st.session_state:
        st.session_state.processing = False


def check_dependencies():
    """Check if required dependencies are installed."""
    manim_ok, manim_msg = check_manim_installed()
    ffmpeg_ok, ffmpeg_msg = check_ffmpeg_installed()
    
    return {
        'manim': {'ok': manim_ok, 'message': manim_msg},
        'ffmpeg': {'ok': ffmpeg_ok, 'message': ffmpeg_msg}
    }


def render_header():
    """Render the main header."""
    st.markdown('<h1 class="main-header">🎬 Prompt to Video</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Transform your ideas into animated videos with AI-powered Manim animations</p>', unsafe_allow_html=True)


def render_sidebar():
    """Render the sidebar with settings."""
    with st.sidebar:
        st.markdown("### ⚙️ Settings")
        
        quality = st.selectbox(
            "Video Quality",
            options=["low", "medium", "high"],
            index=1,
            help="Low: 480p, Medium: 720p, High: 1080p"
        )
        
        max_scenes = st.slider(
            "Max Scenes",
            min_value=1,
            max_value=7,
            value=5,
            help="Maximum number of scenes to generate"
        )
        
        transition = st.selectbox(
            "Transition Effect",
            options=["none", "fade"],
            index=1,
            help="Transition between scenes"
        )
        
        st.markdown("---")
        st.markdown("### 📊 Dependencies")
        
        deps = check_dependencies()
        for dep, status in deps.items():
            if status['ok']:
                st.markdown(f"✅ **{dep.title()}**: Installed")
            else:
                st.markdown(f"❌ **{dep.title()}**: Not found")
                st.caption(status['message'])
        
        return quality, max_scenes, transition


def render_scene_card(scene, index):
    """Render a single scene card."""
    with st.container():
        st.markdown(f"""
        <div class="scene-card">
            <div class="scene-title">🎬 {scene['title']}</div>
            <span class="scene-type">{scene['animation_type'].upper()}</span>
            <p style="color: #e2e8f0; margin-top: 0.5rem;">{scene['description']}</p>
            <p style="color: #718096; font-size: 0.9rem;">⏱️ Estimated: {scene['duration']}s</p>
        </div>
        """, unsafe_allow_html=True)


def generate_all_videos(scenes, quality, transition):
    """Generate all scene videos and combine them."""
    st.session_state.processing = True
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    rendered_paths = []
    total_steps = len(scenes) + 1  # +1 for combining
    
    # Render each scene
    for i, scene in enumerate(scenes):
        status_text.markdown(f"🎨 **Rendering Scene {i + 1}/{len(scenes)}**: {scene['title']}")
        
        # Generate code
        code = generate_manim_code(scene, i + 1)
        st.session_state.generated_code[i] = code
        
        # Render video
        success, msg, video_path = render_scene(
            code, 
            f"Scene{i + 1}", 
            str(OUTPUT_DIR),
            quality
        )
        
        if success and video_path:
            rendered_paths.append(video_path)
        else:
            st.error(f"Failed to render Scene {i + 1}: {msg}")
        
        progress_bar.progress((i + 1) / total_steps)
    
    st.session_state.rendered_videos = rendered_paths
    
    # Combine videos
    if len(rendered_paths) > 0:
        status_text.markdown("🔗 **Combining videos...**")
        
        output_path = str(OUTPUT_DIR / "final_video.mp4")
        success, msg = combine_videos(rendered_paths, output_path, transition)
        
        if success:
            st.session_state.final_video = output_path
            status_text.markdown("✅ **Video generation complete!**")
        else:
            st.error(f"Failed to combine videos: {msg}")
    
    progress_bar.progress(1.0)
    st.session_state.processing = False
    
    return st.session_state.final_video


def main():
    """Main application entry point."""
    init_session_state()
    render_header()
    
    # Sidebar settings
    quality, max_scenes, transition = render_sidebar()
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 📝 Enter Your Prompt")
        
        prompt = st.text_area(
            "Describe what you want to animate",
            placeholder="Example: Explain how photosynthesis works. Show the process of light absorption, water splitting, and glucose production.",
            height=150,
            label_visibility="collapsed"
        )
        
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("🎯 Generate Scenes", use_container_width=True, disabled=st.session_state.processing):
                if prompt:
                    with st.spinner("Analyzing prompt..."):
                        st.session_state.scenes = split_prompt_into_scenes(prompt, max_scenes)
                        st.session_state.generated_code = {}
                        st.session_state.rendered_videos = []
                        st.session_state.final_video = None
                else:
                    st.warning("Please enter a prompt first!")
        
        with col_btn2:
            if st.button("🚀 Generate All", use_container_width=True, disabled=st.session_state.processing or not st.session_state.scenes):
                generate_all_videos(st.session_state.scenes, quality, transition)
                st.rerun()
        
        # Show scenes
        if st.session_state.scenes:
            st.markdown("### 🎬 Generated Scenes")
            for i, scene in enumerate(st.session_state.scenes):
                render_scene_card(scene, i)
    
    with col2:
        st.markdown("### 🎥 Video Output")
        
        if st.session_state.final_video and os.path.exists(st.session_state.final_video):
            st.video(st.session_state.final_video)
            
            # Video info
            duration = get_total_duration(st.session_state.rendered_videos)
            st.markdown(f"""
            <div class="scene-card">
                <p>📊 <strong>Total Duration:</strong> {duration:.1f} seconds</p>
                <p>🎬 <strong>Scenes Rendered:</strong> {len(st.session_state.rendered_videos)}</p>
                <p>📁 <strong>Output:</strong> <code>{st.session_state.final_video}</code></p>
            </div>
            """, unsafe_allow_html=True)
            
            # Download button
            with open(st.session_state.final_video, 'rb') as f:
                st.download_button(
                    label="⬇️ Download Video",
                    data=f,
                    file_name="generated_video.mp4",
                    mime="video/mp4",
                    use_container_width=True
                )
        else:
            st.markdown("""
            <div class="scene-card" style="text-align: center; padding: 3rem;">
                <p style="font-size: 3rem; margin-bottom: 1rem;">🎬</p>
                <p style="color: #a0aec0;">Your generated video will appear here</p>
                <p style="color: #718096; font-size: 0.9rem;">Enter a prompt and click "Generate All" to create your video</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Show generated code (expandable)
        if st.session_state.generated_code:
            with st.expander("🔍 View Generated Manim Code"):
                for i, code in st.session_state.generated_code.items():
                    st.markdown(f"**Scene {i + 1}**")
                    st.code(code, language="python")


if __name__ == "__main__":
    main()
