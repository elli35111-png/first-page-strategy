"""Derivative Animation without LaTeX - Works with basic Manim"""
from manim import *

class DerivativeAsSlope(Scene):
    def construct(self):
        # Setup coordinate system
        ax = Axes(
            x_range=[-2, 4, 1],
            y_range=[-2, 10, 2],
            x_length=8,
            y_length=6,
            tips=False
        )
        self.add(ax)
        
        # Plot f(x) = x^2
        func_graph = ax.plot(lambda x: x**2, x_range=[-2, 3], color=BLUE)
        func_label = Text("f(x) = x^2", font_size=24, color=BLUE)
        func_label.next_to(func_graph, RIGHT, buff=0.5)
        func_label.shift(UP * 1.5)
        self.add(func_graph, func_label)
        
        # Animate: Show the slope concept
        self.wait(1)
        
        # Draw a secant line approaching tangent
        secant = Line(
            ax.c2p(-1, 1), 
            ax.c2p(3, 9),
            color=YELLOW
        )
        secant_label = Text("secant", font_size=20, color=YELLOW)
        secant_label.next_to(secant, LEFT)
        self.play(Create(secant), Write(secant_label))
        self.wait(1)
        
        # Show tangent at x=1
        point = ax.c2p(1, 1)
        dot = Dot(point, color=RED)
        dot_label = Text("P(1, 1)", font_size=18, color=RED)
        dot_label.next_to(dot, DOWN + RIGHT, buff=0.1)
        
        self.play(Create(dot), Write(dot_label))
        self.wait(1)
        
        # Show the tangent line (derivative = 2x, at x=1 slope=2)
        tangent = ax.plot(lambda x: 2*x - 1, x_range=[-0.5, 2], color=RED)
        tangent_label = Text("tangent (slope = 2)", font_size=20, color=RED)
        tangent_label.next_to(tangent, RIGHT, buff=0.5)
        
        self.play(Create(tangent), Write(tangent_label))
        self.wait(2)
        
        # Fade out everything
        self.play(FadeOut(ax, func_graph, func_label, secant, secant_label, 
                         dot, dot_label, tangent, tangent_label))

class ChainRuleVisualization(Scene):
    def construct(self):
        # Title
        title = Text("Chain Rule", font_size=48, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        
        # Formula: d/dx[f(g(x))] = f'(g(x)) * g'(x)
        formula = Text("d/dx[f(g(x))] = f'(g(x)) * g'(x)", font_size=32, color=WHITE)
        formula.move_to(DOWN * 0.5)
        self.play(Write(formula))
        self.wait(2)
        
        # Example
        example = Text("Example: d/dx[(x²+1)³] = 3(x²+1)² · 2x", font_size=28, color=YELLOW)
        example.move_to(DOWN * 2)
        self.play(Write(example))
        self.wait(2)
        
        self.play(FadeOut(title, formula, example))

class PowerRuleVisualization(Scene):
    def construct(self):
        title = Text("Power Rule", font_size=48, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        
        # Formula
        formula = Text("d/dx[xⁿ] = n · xⁿ⁻¹", font_size=36, color=WHITE)
        formula.move_to(DOWN * 0.5)
        self.play(Write(formula))
        self.wait(1)
        
        # Examples
        ex1 = Text("d/dx[x³] = 3x²", font_size=28, color=YELLOW)
        ex2 = Text("d/dx[x⁵] = 5x⁴", font_size=28, color=YELLOW)
        ex3 = Text("d/dx[x¹⁰] = 10x⁹", font_size=28, color=YELLOW)
        
        ex1.move_to(DOWN * 1.5)
        ex2.move_to(DOWN * 2.5)
        ex3.move_to(DOWN * 3.5)
        
        self.play(Write(ex1), Write(ex2), Write(ex3))
        self.wait(2)
        
        self.play(FadeOut(title, formula, ex1, ex2, ex3))

if __name__ == "__main__":
    pass
