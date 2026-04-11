"""
Manim Template: Calculus - Derivatives
======================================
Educational animations demonstrating derivative concepts.
Includes: derivative as slope, power rule, chain rule visualization.

Usage:
    manim -ql -i calculus_derivatives.py SceneName
    manim -qm -i calculus_derivatives.py SceneName
    manim -qh -i calculus_derivatives.py SceneName
"""

from manim import *
import numpy as np


class DerivativeAsSlope(Scene):
    """Visualize the derivative as the slope of a tangent line."""
    
    def construct(self):
        # Title
        title = Text("Derivative as Slope", font_size=48)
        title.to_edge(UP)
        self.add(title)
        
        # Create axes with function
        ax = Axes(
            x_range=[-2, 5, 1],
            y_range=[-2, 8, 1],
            x_length=8,
            y_length=5,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 0.5)
        
        # Function f(x) = x^2
        func = ax.plot(lambda x: x**2, x_range=[-2, 4], color=BLUE)
        func_label = ax.get_graph_label(func, label="f(x) = x^2")
        
        # Tangent line that moves
        def get_tangent(line, x_val):
            derivative = 2 * x_val  # d/dx(x^2) = 2x
            slope = derivative
            y_val = x_val**2
            intercept = y_val - slope * x_val
            line.clear_points()
            line.add(ax.plot(lambda x: slope * x + intercept, x_range=[x_val - 1.5, x_val + 1.5]))
            return line
        
        tangent = VMobject()
        get_tangent(tangent, 1)
        tangent.set_color(RED)
        
        # Slope indicator
        slope_text = Tex("slope = 2", font_size=24, color=RED)
        slope_text.next_to(ax, RIGHT)
        
        # Moving dot on curve
        dot = Dot(color=YELLOW)
        dot.move_to(ax.c2p(1, 1))
        
        # Secant line reference
        secant = Line(ax.c2p(1, 1), ax.c2p(3, 9), color=GREEN, opacity=0.5)
        secant_label = Text("secant", font_size=18, color=GREEN)
        secant_label.next_to(secant, UP, buff=0.1)
        
        self.add(ax, func, func_label)
        
        # Animation sequence
        self.play(Create(dot))
        self.play(Create(tangent))
        self.play(Create(secant))
        self.add(slope_text, secant_label)
        
        # Move tangent along curve
        for x_val in [1.5, 2, 2.5, 3]:
            new_slope = 2 * x_val
            slope_text_new = Tex(f"slope = {new_slope:.1f}", font_size=24, color=RED)
            slope_text_new.next_to(ax, RIGHT)
            get_tangent(tangent, x_val)
            dot.move_to(ax.c2p(x_val, x_val**2))
            self.play(
                dot.animate.move_to(ax.c2p(x_val, x_val**2)),
                Transform(slope_text, slope_text_new),
                run_time=1.5
            )
        
        # Final explanation
        final_text = Text("f'(x) = 2x", font_size=36, color=ORANGE)
        final_text.to_edge(DOWN)
        self.play(Write(final_text))
        self.wait(2)


class PowerRuleVisualization(Scene):
    """Demonstrate the power rule for derivatives."""
    
    def construct(self):
        title = Text("Power Rule: d/dx[xⁿ] = n·xⁿ⁻¹", font_size=40)
        title.to_edge(UP)
        self.add(title)
        
        # Create comparison table
        examples = [
            ("x²", "2x", BLUE, RED),
            ("x³", "3x²", BLUE, RED),
            ("x⁴", "4x³", BLUE, RED),
        ]
        
        rows = []
        for i, (func_str, deriv_str, c1, c2) in enumerate(examples):
            func_tex = Tex(func_str, font_size=36, color=c1)
            arrow = Tex("→", font_size=36)
            deriv_tex = Tex(deriv_str, font_size=36, color=c2)
            
            row = Group(func_tex, arrow, deriv_tex).arrange(RIGHT, buff=0.3)
            row.move_to(UP * (2 - i * 1.2))
            rows.append(row)
        
        # Animate rows appearing
        for row in rows:
            self.play(FadeIn(row), run_time=0.8)
            self.wait(0.3)
        
        # Graph visualization
        ax = Axes(
            x_range=[-2, 3, 1],
            y_range=[-1, 8, 1],
            x_length=6,
            y_length=4,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 1.5 + RIGHT * 3)
        
        func_graph = ax.plot(lambda x: x**2, x_range=[-2, 2.5], color=BLUE)
        deriv_graph = ax.plot(lambda x: 2*x, x_range=[-2, 2.5], color=RED)
        
        func_label = ax.get_graph_label(func_graph, label="f(x) = x²")
        deriv_label = ax.get_graph_label(deriv_graph, label="f'(x) = 2x")
        
        self.add(ax, func_graph, deriv_graph, func_label, deriv_label)
        
        # Legend
        legend = Group(
            Line(color=BLUE), Text("f(x)", font_size=20),
            Line(color=RED), Text("f'(x)", font_size=20)
        ).arrange(RIGHT, buff=0.2)
        legend.to_edge(DOWN)
        self.add(legend)
        
        self.wait(2)


class ChainRuleVisualization(Scene):
    """Visualize the chain rule: d/dx[f(g(x))] = f'(g(x))·g'(x)"""
    
    def construct(self):
        title = Text("Chain Rule", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Formula box
        formula = Tex(
            "\\frac{d}{dx}[f(g(x))] = f'(g(x)) \\cdot g'(x)",
            font_size=36,
            color=ORANGE
        )
        formula.move_to(UP * 2.5)
        
        frame = SurroundingRectangle(formula, color=ORANGE, buff=0.3)
        
        self.add(formula, frame)
        
        # Example: d/dx[(2x+1)³] = 3(2x+1)²·2
        example_label = Text("Example:", font_size=28, color=WHITE)
        example_label.to_edge(LEFT).shift(RIGHT * 2 + UP * 1)
        self.add(example_label)
        
        example = Tex(
            "\\frac{d}{dx}[(2x+1)^3] = 3(2x+1)^2 \\cdot 2",
            font_size=32
        )
        example.next_to(example_label, DOWN)
        self.play(Write(example))
        
        # Three-layer visualization
        layers = [
            ("(2x+1)³", BLUE, "Outer layer"),
            ("2x+1", GREEN, "Inner layer"),
            ("2", RED, "Derivative"),
        ]
        
        boxes = []
        for i, (text, color, label) in enumerate(layers):
            box = RoundedRectangle(
                Text(text, font_size=28, color=color),
                width=2.5, height=1,
                corner_radius=0.2,
                color=color
            )
            box.shift(LEFT * 3 + DOWN * (i - 1) * 1.5)
            label_tex = Text(label, font_size=18, color=color)
            label_tex.next_to(box, RIGHT)
            
            boxes.append(Group(box, label_tex))
        
        # Animate boxes appearing
        for box in boxes:
            self.play(FadeIn(box), run_time=0.6)
        
        # Show multiplication
        mult_sign = Tex("×", font_size=40, color=ORANGE)
        mult_sign.move_to(boxes[1].get_center() + RIGHT * 1.5 + UP * 0.75)
        
        result = Text("= 6(2x+1)²", font_size=32, color=YELLOW)
        result.next_to(boxes[2], RIGHT, buff=0.5)
        
        self.add(mult_sign)
        self.play(Write(result))
        
        self.wait(2)


class DerivativeNotationComparison(Scene):
    """Compare different derivative notations side by side."""
    
    def construct(self):
        title = Text("Derivative Notations", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        notations = [
            ("Leibniz", "\\frac{df}{dx}", "Classic notation"),
            ("Lagrange", "f'(x)", "Prime notation"),
            ("Newton", "\\dot{f}", "Physics notation"),
            ("Limit", "\\lim_{h \\to 0} \\frac{f(x+h)-f(x)}{h}", "Definition"),
        ]
        
        colors = [BLUE, GREEN, ORANGE, RED]
        
        # Create a grid layout
        for i, (name, notation, desc) in enumerate(notations):
            col = i % 2
            row = i // 2
            
            name_tex = Text(name, font_size=28, color=colors[i])
            notation_tex = Tex(notation, font_size=40, color=colors[i])
            desc_tex = Text(desc, font_size=20, color=WHITE)
            
            group = Group(name_tex, notation_tex, desc_tex).arrange(DOWN, buff=0.2)
            group.move_to(LEFT * 3 + UP * 1.5 + RIGHT * col * 5 + DOWN * row * 2)
            
            self.add(group)
        
        self.wait(2)


class SecantToTangentLimit(Scene):
    """Show how secant lines approach tangent as delta x → 0."""
    
    def construct(self):
        title = Text("Secant → Tangent: The Limit Process", font_size=40)
        title.to_edge(UP)
        self.add(title)
        
        ax = Axes(
            x_range=[-1, 5, 1],
            y_range=[-1, 10, 2],
            x_length=9,
            y_length=5,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 0.5)
        
        func = ax.plot(lambda x: 0.5*x**2, x_range=[0, 4.5], color=BLUE)
        func_label = ax.get_graph_label(func, label="f(x)")
        
        self.add(ax, func, func_label)
        
        # Fixed point
        x0 = 1.5
        fixed_dot = Dot(ax.c2p(x0, 0.5*x0**2), color=YELLOW)
        fixed_label = Text("P", font_size=20, color=YELLOW)
        fixed_label.next_to(fixed_dot, UP + LEFT, buff=0.1)
        
        self.add(fixed_dot, fixed_label)
        
        # Moving point and secant
        dx_values = [2, 1.5, 1, 0.5, 0.2, 0.1]
        
        for dx in dx_values:
            x1 = x0 + dx
            y1 = 0.5 * x1**2
            y0 = 0.5 * x0**2
            
            moving_dot = Dot(ax.c2p(x1, y1), color=RED)
            secant = Line(
                ax.c2p(x0, y0),
                ax.c2p(x1, y1),
                color=GREEN
            )
            
            slope = (y1 - y0) / dx
            dx_text = Tex(f"Δx = {dx:.1f}", font_size=24, color=GREEN)
            slope_text = Tex(f"slope ≈ {slope:.2f}", font_size=24, color=RED)
            
            dx_text.to_edge(RIGHT).shift(UP * 2)
            slope_text.to_edge(RIGHT).shift(UP * 1)
            
            self.add(moving_dot, secant, dx_text, slope_text)
            
            self.wait(0.8)
            
            if dx > 0.1:
                self.remove(moving_dot, secant, dx_text, slope_text)
        
        # Final tangent
        tangent_slope = x0  # derivative of 0.5*x^2 is x
        tangent_line = ax.plot(
            lambda x: tangent_slope * (x - x0) + 0.5*x0**2,
            x_range=[0, 4],
            color=ORANGE
        )
        tangent_label = Text("Tangent", font_size=20, color=ORANGE)
        tangent_label.next_to(tangent_line, DOWN, buff=0.5)
        
        final_eq = Tex("f'(x₀) = x₀", font_size=32, color=ORANGE)
        final_eq.to_edge(DOWN)
        
        self.play(Create(tangent_line))
        self.add(tangent_label, final_eq)
        
        self.wait(2)


if __name__ == "__main__":
    # Quick test - run with: manim -ql calculus_derivatives.py
    print("Available scenes:")
    print("  - DerivativeAsSlope")
    print("  - PowerRuleVisualization")
    print("  - ChainRuleVisualization")
    print("  - DerivativeNotationComparison")
    print("  - SecantToTangentLimit")
