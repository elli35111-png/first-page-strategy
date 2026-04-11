"""
Manim Template: Calculus - Limits
=================================
Educational animations demonstrating limit concepts.
Includes: epsilon-delta, continuity, L'Hopital's rule.

Usage:
    manim -ql calculus_limits.py SceneName
    manim -qm calculus_limits.py SceneName
"""

from manim import *
import numpy as np


class LimitDefinition(Scene):
    """Visualize the formal definition of a limit."""
    
    def construct(self):
        title = Text("Definition of a Limit", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # epsilon-delta definition
        definition = Tex(
            "\\lim_{x \\to a} f(x) = L",
            font_size=36,
            color=ORANGE
        )
        definition.to_edge(LEFT).shift(RIGHT * 2 + UP * 2)
        self.add(definition)
        
        formula = Tex(
            "\\forall \\epsilon > 0, \\exists \\delta > 0 \\text{ s.t. }",
            font_size=28,
            color=WHITE
        )
        formula2 = Tex(
            "0 < |x - a| < \\delta \\implies |f(x) - L| < \\epsilon",
            font_size=28,
            color=YELLOW
        )
        
        formula.next_to(definition, DOWN, buff=0.3)
        formula2.next_to(formula, DOWN, buff=0.3)
        
        self.add(formula, formula2)
        
        # Visual demonstration
        ax = Axes(
            x_range=[-2, 5, 1],
            y_range=[-1, 5, 1],
            x_length=6,
            y_length=4,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 1.5 + RIGHT * 2)
        
        func = ax.plot(lambda x: (x**2 - 1)/(x - 1), x_range=[-1.5, 4.5], color=BLUE)
        func_label = ax.get_graph_label(func, label="f(x)")
        
        # Indicate hole at x=1
        hole = Circle(radius=0.08, color=WHITE, fill_opacity=0)
        hole.move_to(ax.c2p(1, 2))
        
        self.add(ax, func, func_label, hole)
        
        # Label
        limit_val = Tex("lim = 2", font_size=24, color=GREEN)
        limit_val.next_to(hole, UP, buff=0.3)
        self.add(limit_val)
        
        self.wait(2)


class SqueezeTheorem(Scene):
    """Visualize the squeeze theorem."""
    
    def construct(self):
        title = Text("Squeeze Theorem", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        ax = Axes(
            x_range=[-2, 4, 1],
            y_range=[-2, 4, 1],
            x_length=8,
            y_length=5,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 0.5)
        
        # g(x) = x^2
        g_func = ax.plot(lambda x: x**2, x_range=[-2, 3.5], color=RED, stroke_opacity=0.8)
        g_label = ax.get_graph_label(g_func, label="g(x) = x²")
        
        # h(x) = -x^2
        h_func = ax.plot(lambda x: -x**2 + 4, x_range=[-2, 3.5], color=RED, stroke_opacity=0.8)
        
        # f(x) = x^2 sin(1/x) squeezed
        def f(x):
            if abs(x) < 0.001:
                return 0
            return x**2 * np.sin(1/x)
        
        f_func = ax.plot(f, x_range=[-2, 3.5], color=BLUE)
        f_label = ax.get_graph_label(f_func, label="f(x)")
        
        self.add(ax, g_func, h_func, f_func, g_label, f_label)
        
        # Labels for bounding functions
        g_tex = Tex("g(x) ≤ f(x) ≤ h(x)", font_size=28, color=RED)
        h_tex = Tex("h(x) = -g(x) + 4", font_size=24, color=RED)
        h_tex.next_to(h_func, UP)
        
        self.add(g_tex, h_tex)
        
        # Conclusion
        conclusion = Tex("Since g(x) → 0 and h(x) → 0, then f(x) → 0", font_size=28, color=GREEN)
        conclusion.to_edge(DOWN)
        
        self.play(Write(conclusion))
        
        self.wait(2)


class ContinuityVisualization(Scene):
    """Demonstrate types of discontinuity."""
    
    def construct(self):
        title = Text("Continuity & Discontinuity", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Three examples side by side
        scenarios = [
            ("Removable", lambda x: (x**2 - 1)/(x - 1) if x != 1 else 2, 1, 2),
            ("Jump", lambda x: 1 if x < 2 else 2, 2, None),
            ("Infinite", lambda x: 1/(x - 2) if abs(x - 2) > 0.01 else (100 if x > 2 else -100), 2, None),
        ]
        
        colors = [BLUE, GREEN, RED]
        names = ["Removable", "Jump", "Infinite"]
        
        for i, (name, func, x_val, fill) in enumerate(scenarios):
            ax = Axes(
                x_range=[-1, 5, 1],
                y_range=[-3, 5, 1],
                x_length=3.5,
                y_length=3,
                axis_config={"include_tip": False},
            )
            ax.move_to(LEFT * 4 + RIGHT * i * 3.5 + DOWN * 0.5)
            
            graph = ax.plot(func, x_range=[-1, 4.9], color=colors[i])
            
            self.add(ax, graph)
            
            # Label
            name_tex = Text(name, font_size=24, color=colors[i])
            name_tex.next_to(ax, UP)
            self.add(name_tex)
        
        self.wait(2)


class LimitInfinity(Scene):
    """Visualize limits at infinity."""
    
    def construct(self):
        title = Text("Limits at Infinity", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        ax = Axes(
            x_range=[-5, 10, 2],
            y_range=[-2, 5, 1],
            x_length=8,
            y_length=5,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 0.5)
        
        # f(x) = (x^2 + 1)/(x + 1)
        func = ax.plot(lambda x: (x**2 + 1)/(x + 1) if abs(x + 1) > 0.05 else 0, x_range=[-4.9, 9], color=BLUE)
        func_label = ax.get_graph_label(func, label="f(x) = (x²+1)/(x+1)")
        
        # Horizontal asymptote
        asymp = ax.plot(lambda x: x - 1, x_range=[-4.9, 9], color=RED, stroke_opacity=0.5)
        asymp_label = Text("y = x - 1", font_size=20, color=RED)
        asymp_label.next_to(asymp, DOWN)
        
        self.add(ax, func, func_label, asymp, asymp_label)
        
        # Explanation
        explanation = Tex("\\lim_{x \\to \\infty} \\frac{x^2+1}{x+1} = \\infty", font_size=32)
        explanation.to_edge(DOWN)
        
        self.play(Write(explanation))
        
        self.wait(2)


class LHopitalsRule(Scene):
    """Visualize L'Hopital's rule."""
    
    def construct(self):
        title = Text("L'Hôpital's Rule", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Condition
        condition = Tex(
            "\\text{If } \\lim_{x \\to a} \\frac{f(x)}{g(x)} = \\frac{0}{0} \\text{ or } \\frac{\\infty}{\\infty}",
            font_size=28,
            color=ORANGE
        )
        condition.to_edge(UP).shift(DOWN * 0.8)
        
        self.add(condition)
        
        # Formula
        formula = Tex(
            "\\text{then } \\lim_{x \\to a} \\frac{f(x)}{g(x)} = \\lim_{x \\to a} \\frac{f'(x)}{g'(x)}",
            font_size=32,
            color=YELLOW
        )
        formula.move_to(UP * 1.5)
        
        frame = SurroundingRectangle(formula, color=YELLOW, buff=0.3)
        
        self.add(formula, frame)
        
        # Example
        example_label = Text("Example:", font_size=28)
        example_label.to_edge(LEFT).shift(RIGHT * 2 + UP * 0.5)
        self.add(example_label)
        
        # Example: lim sin(x)/x as x->0
        example1_in = Tex("\\lim_{x \\to 0} \\frac{\\sin x}{x} = \\frac{0}{0}", font_size=32)
        example1_in.next_to(example_label, DOWN)
        
        example1_out = Tex("\\Downarrow", font_size=32, color=ORANGE)
        example1_out.next_to(example1_in, DOWN)
        
        example1_result = Tex("= \\lim_{x \\to 0} \\frac{\\cos x}{1} = 1", font_size=32, color=GREEN)
        example1_result.next_to(example1_out, DOWN)
        
        self.add(example1_in, example1_out, example1_result)
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - LimitDefinition")
    print("  - SqueezeTheorem")
    print("  - ContinuityVisualization")
    print("  - LimitInfinity")
    print("  - LHopitalsRule")
