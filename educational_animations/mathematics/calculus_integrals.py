"""
Manim Template: Calculus - Integrals
====================================
Educational animations demonstrating integral concepts.
Includes: Riemann sums, antiderivatives, area under curve.

Usage:
    manim -ql integrals.py SceneName
    manim -qm integrals.py SceneName
"""

from manim import *
import numpy as np


class RiemannSumVisualization(Scene):
    """Visualize Riemann sums approaching the exact integral."""
    
    def construct(self):
        title = Text("Riemann Sums", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        ax = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 8, 2],
            x_length=8,
            y_length=5,
            axis_config={"include_tip": False},
        )
        ax.move_to(DOWN * 0.5)
        
        func = ax.plot(lambda x: 0.5*x**2 + 1, x_range=[0, 4], color=BLUE)
        func_label = ax.get_graph_label(func, label="f(x)")
        
        self.add(ax, func, func_label)
        
        # Function for rectangles
        def rectangles(n, color=BLUE):
            dx = 4.0 / n
            rects = []
            for i in range(n):
                x_left = i * dx
                x_right = (i + 1) * dx
                height = 0.5 * x_left**2 + 1
                rect = Rectangle(
                    width=dx * ax.get_x_unit_size(),
                    height=height * ax.get_y_unit_size(),
                    fill_opacity=0.3,
                    stroke_opacity=0.8,
                    color=color
                )
                rect.move_to(ax.c2p(x_left + dx/2, height/2))
                rects.append(rect)
            return Group(*rects)
        
        n_values = [4, 8, 16, 32]
        colors = [BLUE, GREEN, ORANGE, RED]
        
        for n, color in zip(n_values, colors):
            rects = rectangles(n, color)
            
            area_text = Tex(f"n = {n}", font_size=28, color=color)
            area_text.to_edge(RIGHT)
            
            if n == 4:
                self.add(rects)
                self.add(area_text)
            else:
                self.play(Transform(prev_rects, rects), Transform(area_text, area_text))
            
            prev_rects = rects
            self.wait(0.8)
        
        # Show exact integral
        exact = Tex("\\int_0^4 f(x)dx = \\lim_{n \\to \\infty} \\sum f(x_i)\\Delta x", font_size=28)
        exact.to_edge(DOWN)
        self.play(Write(exact))
        
        self.wait(2)


class AntiderivativeVisualization(Scene):
    """Show integration as finding the antiderivative."""
    
    def construct(self):
        title = Text("Integration: The Antiderivative", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        ax = Axes(
            x_range=[-2, 4, 1],
            y_range=[-3, 10, 2],
            x_length=8,
            y_length=5,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 0.5)
        
        # f'(x) = 2x
        deriv = ax.plot(lambda x: 2*x, x_range=[-2, 3.5], color=RED)
        deriv_label = ax.get_graph_label(deriv, label="f'(x) = 2x")
        
        # F(x) = x^2 + C
        func = ax.plot(lambda x: x**2, x_range=[-2, 3.5], color=BLUE)
        func_label = ax.get_graph_label(func, label="F(x) = x² + C")
        
        self.add(ax, deriv, deriv_label, func, func_label)
        
        # Show that integration reverses differentiation
        eq1 = Tex("d/dx[F(x)] = f'(x)", font_size=32, color=ORANGE)
        eq2 = Tex("\\int f'(x)dx = F(x) + C", font_size=32, color=GREEN)
        
        eq1.to_edge(LEFT).shift(RIGHT * 1.5 + UP * 2.5)
        eq2.to_edge(LEFT).shift(RIGHT * 1.5 + UP * 1.8)
        
        bracket = Brace(Group(eq1, eq2), LEFT)
        
        self.add(eq1, eq2, bracket)
        
        self.wait(2)


class AreaUnderCurve(Scene):
    """Visualize definite integral as area under curve."""
    
    def construct(self):
        title = Text("Area Under the Curve", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        ax = Axes(
            x_range=[0, 3, 1],
            y_range=[0, 6, 1],
            x_length=7,
            y_length=5,
            axis_config={"include_tip": False},
        )
        ax.move_to(DOWN * 0.3)
        
        func = ax.plot(lambda x: 0.5*x**2 + 1, x_range=[0, 3], color=BLUE)
        
        self.add(ax, func)
        
        # Filled region
        lower = lambda x: 0
        area = ax.get_area(func, x_range=[0, 3], color=BLUE, fill_opacity=0.4)
        
        self.play(Create(area), run_time=1.5)
        
        # Bounds labels
        a_label = Tex("a", font_size=24, color=YELLOW)
        b_label = Tex("b", font_size=24, color=YELLOW)
        a_label.move_to(ax.c2p(0, -0.5))
        b_label.move_to(ax.c2p(3, -0.5))
        
        self.add(a_label, b_label)
        
        # Integral notation
        integral = Tex("\\int_a^b f(x)dx = \\text{Area}", font_size=36)
        integral.to_edge(DOWN)
        
        bracket = Brace(integral, DOWN)
        
        self.add(integral, bracket)
        
        self.wait(2)


class FundamentalTheoremVisualization(Scene):
    """Demonstrate the Fundamental Theorem of Calculus."""
    
    def construct(self):
        title = Text("Fundamental Theorem of Calculus", font_size=36)
        title.to_edge(UP)
        self.add(title)
        
        # Two panels
        left_ax = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 8, 2],
            x_length=5,
            y_length=4,
            axis_config={"include_tip": False},
        )
        left_ax.move_to(LEFT * 3 + DOWN * 0.5)
        
        right_ax = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 10, 2],
            x_length=5,
            y_length=4,
            axis_config={"include_tip": False},
        )
        right_ax.move_to(RIGHT * 3 + DOWN * 0.5)
        
        # Functions
        f = left_ax.plot(lambda x: 0.5*x**2 + 1, x_range=[0, 4], color=BLUE)
        
        # Accumulation function A(x)
        def A(x):
            # Numerical integration: ∫₀ˣ (0.5*t² + 1) dt
            result = 0
            dt = 0.01
            for t in np.arange(0, x, dt):
                result += (0.5*t**2 + 1) * dt
            return result
        
        points = [left_ax.c2p(x, A(x)) for x in np.linspace(0, 4, 100)]
        accumulation = VMobject()
        accumulation.set_points_smoothly(points)
        accumulation.set_color(GREEN)
        
        self.add(left_ax, right_ax, f, accumulation)
        
        # Labels
        f_label = left_ax.get_graph_label(f, label="f(x)")
        A_label = right_ax.get_graph_label(accumulation, label="A(x) = ∫f(x)")
        
        self.add(f_label, A_label)
        
        # Theorem statement
        theorem = Tex(
            "A'(x) = f(x) \quad \\text{where} \\quad A(x) = \\int_0^x f(t)dt",
            font_size=28,
            color=ORANGE
        )
        theorem.to_edge(DOWN)
        
        self.play(Write(theorem))
        
        self.wait(2)


class IntegrationByParts(Scene):
    """Visualize integration by parts formula."""
    
    def construct(self):
        title = Text("Integration by Parts", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Formula
        formula = Tex(
            "\\int u\\,dv = uv - \\int v\\,du",
            font_size=48,
            color=ORANGE
        )
        formula.move_to(UP * 2.5)
        frame = SurroundingRectangle(formula, color=ORANGE, buff=0.3)
        
        self.add(formula, frame)
        
        # Example
        example_label = Text("Example:", font_size=28)
        example_label.to_edge(LEFT).shift(RIGHT * 2 + UP * 1)
        self.add(example_label)
        
        example_in = Tex("\\int x e^x dx", font_size=36)
        example_in.next_to(example_label, DOWN)
        
        self.add(example_in)
        
        # Process
        steps = [
            ("u = x", "du = dx", BLUE),
            ("dv = e^x dx", "v = e^x", GREEN),
        ]
        
        boxes = []
        for i, (u_text, v_text, color) in enumerate(steps):
            box = RoundedRectangle(
                Group(
                    Tex(u_text, font_size=28, color=color),
                    Tex(v_text, font_size=28, color=color)
                ).arrange(DOWN, buff=0.2),
                width=2.5, height=1.2,
                corner_radius=0.15,
                color=color
            )
            box.shift(LEFT * 2 + DOWN * (i - 0.5) * 1.5)
            boxes.append(box)
        
        for box in boxes:
            self.play(Create(box), run_time=0.5)
        
        # Result
        result = Tex("= xe^x - e^x + C", font_size=36, color=YELLOW)
        result.next_to(example_in, DOWN, buff=0.5)
        
        self.play(Write(result))
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - RiemannSumVisualization")
    print("  - AntiderivativeVisualization")
    print("  - AreaUnderCurve")
    print("  - FundamentalTheoremVisualization")
    print("  - IntegrationByParts")
