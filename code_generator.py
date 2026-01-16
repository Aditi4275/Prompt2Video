"""
Manim Code Generator Module
Generates Manim Python code for different animation types.
"""

from typing import Dict
import textwrap


def generate_manim_code(scene: Dict, scene_index: int) -> str:
    """
    Generate Manim Python code for a scene.
    
    Args:
        scene: Scene dictionary with description and animation_type
        scene_index: Index of the scene for unique class naming
        
    Returns:
        Complete Manim Python code as a string
    """
    animation_type = scene.get('animation_type', 'text')
    description = scene.get('description', '')
    class_name = f"Scene{scene_index}"
    
    generators = {
        'text': _generate_text_scene,
        'math': _generate_math_scene,
        'shapes': _generate_shapes_scene,
        'graph': _generate_graph_scene,
        'diagram': _generate_diagram_scene,
        'code': _generate_code_scene,
    }
    
    generator = generators.get(animation_type, _generate_text_scene)
    return generator(class_name, description, scene)


def _generate_text_scene(class_name: str, description: str, scene: Dict) -> str:
    """Generate a text-based animation scene."""
    # Escape quotes in description
    safe_desc = description.replace('"', '\\"').replace("'", "\\'")
    
    # Split into lines if too long
    if len(safe_desc) > 50:
        words = safe_desc.split()
        mid = len(words) // 2
        line1 = ' '.join(words[:mid])
        line2 = ' '.join(words[mid:])
        text_content = f'"{line1}\\n{line2}"'
    else:
        text_content = f'"{safe_desc}"'
    
    return textwrap.dedent(f'''
        from manim import *
        
        class {class_name}(Scene):
            def construct(self):
                # Title
                title = Text({text_content}, font_size=36)
                title.set_color_by_gradient(BLUE, PURPLE)
                
                # Animate
                self.play(Write(title), run_time=2)
                self.wait(1)
                self.play(title.animate.scale(0.8).to_edge(UP), run_time=1)
                self.wait(0.5)
                
                # Add decorative elements
                underline = Line(
                    start=title.get_left() + DOWN * 0.3,
                    end=title.get_right() + DOWN * 0.3,
                    color=YELLOW
                )
                self.play(Create(underline), run_time=0.5)
                self.wait(1)
    ''').strip()


def _generate_math_scene(class_name: str, description: str, scene: Dict) -> str:
    """Generate a math equation animation scene."""
    return textwrap.dedent(f'''
        from manim import *
        
        class {class_name}(Scene):
            def construct(self):
                # Title
                title = Text("{description[:40]}...", font_size=28) if len("{description}") > 40 else Text("{description}", font_size=28)
                title.to_edge(UP)
                self.play(Write(title), run_time=1)
                
                # Sample equation (representing the concept)
                equation = MathTex(r"E = mc^2", font_size=72)
                equation.set_color(YELLOW)
                
                self.play(Write(equation), run_time=2)
                self.wait(1)
                
                # Transform to expanded form
                expanded = MathTex(r"E = \\gamma m_0 c^2", font_size=72)
                expanded.set_color(GREEN)
                
                self.play(Transform(equation, expanded), run_time=1.5)
                self.wait(1)
                
                # Box the result
                box = SurroundingRectangle(equation, color=BLUE, buff=0.3)
                self.play(Create(box), run_time=0.5)
                self.wait(1)
    ''').strip()


def _generate_shapes_scene(class_name: str, description: str, scene: Dict) -> str:
    """Generate a shapes/geometry animation scene."""
    return textwrap.dedent(f'''
        from manim import *
        
        class {class_name}(Scene):
            def construct(self):
                # Title
                title = Text("{description[:40]}", font_size=28)
                title.to_edge(UP)
                self.play(Write(title), run_time=1)
                
                # Create shapes
                circle = Circle(radius=1, color=BLUE, fill_opacity=0.5)
                square = Square(side_length=2, color=RED, fill_opacity=0.5)
                triangle = Triangle(color=GREEN, fill_opacity=0.5)
                
                shapes = VGroup(circle, square, triangle)
                shapes.arrange(RIGHT, buff=1)
                
                # Animate shapes appearing
                self.play(
                    DrawBorderThenFill(circle),
                    DrawBorderThenFill(square),
                    DrawBorderThenFill(triangle),
                    run_time=2
                )
                self.wait(1)
                
                # Rotate and scale
                self.play(
                    Rotate(circle, angle=PI),
                    square.animate.scale(1.2),
                    triangle.animate.shift(UP * 0.5),
                    run_time=1.5
                )
                self.wait(1)
    ''').strip()


def _generate_graph_scene(class_name: str, description: str, scene: Dict) -> str:
    """Generate a graph/chart animation scene."""
    return textwrap.dedent(f'''
        from manim import *
        
        class {class_name}(Scene):
            def construct(self):
                # Title
                title = Text("{description[:40]}", font_size=28)
                title.to_edge(UP)
                self.play(Write(title), run_time=1)
                
                # Create axes
                axes = Axes(
                    x_range=[0, 5, 1],
                    y_range=[0, 6, 1],
                    x_length=6,
                    y_length=4,
                    axis_config={{"include_tip": True, "color": WHITE}}
                )
                labels = axes.get_axis_labels(x_label="x", y_label="y")
                
                self.play(Create(axes), Write(labels), run_time=1.5)
                
                # Plot a function
                graph = axes.plot(lambda x: x**0.5 * 2, color=YELLOW)
                graph_label = axes.get_graph_label(graph, label="f(x)")
                
                self.play(Create(graph), Write(graph_label), run_time=2)
                self.wait(1)
                
                # Add area under curve
                area = axes.get_area(graph, x_range=[0, 4], color=BLUE, opacity=0.3)
                self.play(FadeIn(area), run_time=1)
                self.wait(1)
    ''').strip()


def _generate_diagram_scene(class_name: str, description: str, scene: Dict) -> str:
    """Generate a diagram/flowchart animation scene."""
    return textwrap.dedent(f'''
        from manim import *
        
        class {class_name}(Scene):
            def construct(self):
                # Title
                title = Text("{description[:40]}", font_size=28)
                title.to_edge(UP)
                self.play(Write(title), run_time=1)
                
                # Create flow diagram
                box1 = RoundedRectangle(corner_radius=0.2, width=2, height=1, color=BLUE)
                box1.shift(LEFT * 3)
                text1 = Text("Start", font_size=20).move_to(box1)
                
                box2 = RoundedRectangle(corner_radius=0.2, width=2, height=1, color=GREEN)
                text2 = Text("Process", font_size=20).move_to(box2)
                
                box3 = RoundedRectangle(corner_radius=0.2, width=2, height=1, color=RED)
                box3.shift(RIGHT * 3)
                text3 = Text("End", font_size=20).move_to(box3)
                
                # Arrows
                arrow1 = Arrow(box1.get_right(), box2.get_left(), buff=0.1, color=WHITE)
                arrow2 = Arrow(box2.get_right(), box3.get_left(), buff=0.1, color=WHITE)
                
                # Animate
                self.play(Create(box1), Write(text1), run_time=0.8)
                self.play(GrowArrow(arrow1), run_time=0.5)
                self.play(Create(box2), Write(text2), run_time=0.8)
                self.play(GrowArrow(arrow2), run_time=0.5)
                self.play(Create(box3), Write(text3), run_time=0.8)
                self.wait(1)
    ''').strip()


def _generate_code_scene(class_name: str, description: str, scene: Dict) -> str:
    """Generate a code display animation scene."""
    return textwrap.dedent(f'''
        from manim import *
        
        class {class_name}(Scene):
            def construct(self):
                # Title
                title = Text("{description[:40]}", font_size=28)
                title.to_edge(UP)
                self.play(Write(title), run_time=1)
                
                # Code block
                code = Code(
                    code="""def hello_world():
    print("Hello, World!")
    return True""",
                    tab_width=4,
                    background="window",
                    language="python",
                    font="Monospace",
                    font_size=24,
                    line_spacing=0.6
                )
                
                self.play(FadeIn(code), run_time=1.5)
                self.wait(1)
                
                # Highlight effect
                highlight = SurroundingRectangle(code, color=YELLOW, buff=0.2)
                self.play(Create(highlight), run_time=0.5)
                self.wait(1)
    ''').strip()
