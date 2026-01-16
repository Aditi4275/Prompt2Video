<p align="center">
  <h1 align="center">🎬 Prompt-to-Video</h1>
  <p align="center">
    <strong>Transform text prompts into stunning animated videos using AI-powered Manim animations</strong>
  </p>
  <p align="center">
    <a href="#features">Features</a> •
    <a href="#demo">Demo</a> •
    <a href="#installation">Installation</a> •
    <a href="#usage">Usage</a> •
    <a href="#architecture">Architecture</a>
  </p>
</p>

---

## ✨ Features

- **🎯 Smart Scene Splitting** — Automatically breaks down complex prompts into multiple coherent scenes
- **🎨 Multiple Animation Types** — Support for text, math equations, shapes, graphs, diagrams, and code animations
- **🔗 Seamless Video Combining** — Merge multiple scenes with smooth fade transitions
- **⚡ All-in-One Generation** — Generate complete videos from a single prompt with one click
- **🎚️ Quality Control** — Choose between low (480p), medium (720p), or high (1080p) output quality
- **🖥️ Beautiful UI** — Premium dark-themed Streamlit interface with real-time progress tracking

## 🎥 Demo

Enter a text prompt describing what you want to animate, and watch as the application:

1. **Analyzes** your prompt and splits it into logical scenes
2. **Generates** Manim Python code for each animation type
3. **Renders** individual scene videos
4. **Combines** everything into a polished final video

## 🚀 Installation

### Prerequisites

Make sure you have the following installed on your system:

- **Python 3.8+**
- **FFmpeg** — Required for video processing
- **LaTeX** (optional) — Required for math equation rendering

#### Installing FFmpeg

<details>
<summary><strong>Ubuntu/Debian</strong></summary>

```bash
sudo apt update
sudo apt install ffmpeg
```
</details>

<details>
<summary><strong>macOS (Homebrew)</strong></summary>

```bash
brew install ffmpeg
```
</details>

<details>
<summary><strong>Windows</strong></summary>

Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to your PATH.
</details>

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/prompt-to-video.git
   cd prompt-to-video
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify installation**
   ```bash
   manim --version
   ffmpeg -version
   ```

## 📖 Usage

### Starting the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`.

### Generating Videos

1. **Enter your prompt** — Describe what you want to animate in natural language
2. **Configure settings** (optional):
   - Adjust number of scenes
   - Select video quality
   - Choose transition style
3. **Generate** — Click "Generate All Videos" for a complete video, or generate scenes individually
4. **Download** — Save your finished video

### Example Prompts

| Prompt | Result |
|--------|--------|
| "Explain the Pythagorean theorem step by step" | Math animation with equation transforms |
| "Show how a bubble sort algorithm works" | Code visualization with step-by-step execution |
| "Draw a circle transforming into a square" | Shape morphing animation |
| "Create a bar chart showing sales data" | Graph animation with data visualization |

## 🏗️ Architecture

```
prompt-to-video/
├── app.py              # Main Streamlit application
├── scene_splitter.py   # Prompt analysis & scene extraction
├── code_generator.py   # Manim code generation engine
├── video_renderer.py   # Manim execution & rendering
├── video_combiner.py   # FFmpeg-based video merging
└── requirements.txt    # Python dependencies
```

### Module Overview

| Module | Description |
|--------|-------------|
| `app.py` | Streamlit UI with dark theme, session state management, and video preview |
| `scene_splitter.py` | NLP-based prompt parsing that identifies scene boundaries and animation types |
| `code_generator.py` | Template-based Manim code generation for 6 different animation styles |
| `video_renderer.py` | Subprocess management for Manim CLI with quality presets |
| `video_combiner.py` | FFmpeg integration for concatenation with optional fade transitions |

### Animation Types

The code generator supports these animation types:

- **Text** — Animated text with write effects and transforms
- **Math** — LaTeX equations with step-by-step derivations  
- **Shapes** — Geometric primitives with morphing animations
- **Graphs** — Data visualization with animated plotting
- **Diagrams** — Flowcharts and process diagrams
- **Code** — Syntax-highlighted code with highlighting effects

## ⚙️ Configuration

### Quality Settings

| Quality | Resolution | FPS | Use Case |
|---------|------------|-----|----------|
| Low | 480p | 15 | Quick previews |
| Medium | 720p | 30 | Standard output |
| High | 1080p | 60 | Production quality |

### Transition Options

- **None** — Direct concatenation (fastest)
- **Fade** — Smooth fade between scenes
- **Dissolve** — Cross-dissolve effect

## 🛠️ Troubleshooting

<details>
<summary><strong>Manim not found</strong></summary>

Ensure Manim is properly installed:
```bash
pip install manim
manim --version
```
</details>

<details>
<summary><strong>FFmpeg not found</strong></summary>

Verify FFmpeg is in your PATH:
```bash
ffmpeg -version
```
If not found, install it using your system's package manager.
</details>

<details>
<summary><strong>LaTeX errors in math animations</strong></summary>

Install a LaTeX distribution:
- **Ubuntu**: `sudo apt install texlive-full`
- **macOS**: `brew install --cask mactex`
- **Windows**: Install [MiKTeX](https://miktex.org/)
</details>

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgements

- [Manim Community](https://www.manim.community/) — The powerful animation engine
- [Streamlit](https://streamlit.io/) — The beautiful web framework
- [FFmpeg](https://ffmpeg.org/) — Video processing backbone

---

<p align="center">
  Made with ❤️ for creative educators and content creators
</p>
