"""
Manim Template: Geometry - Circles and Triangles
=================================================
Educational animations for geometry concepts.
Includes: Circle theorems, Triangle properties, Proofs.

Usage:
    manim -ql geometry_basics.py SceneName
    manim -qm geometry_basics.py SceneName
"""

from manim import *
import numpy as np


class CircleTheorem(Scene):
    """Visualize inscribed angle theorem."""
    
    def construct(self):
        title = Text("Inscribed Angle Theorem", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Circle
        circle = Circle(radius=3, color=BLUE, fill_opacity=0.1)
        circle.move_to(ORIGIN)
        
        # Center
        center = Dot(color=RED)
        center_label = Text("O", font_size=24, color=RED)
        center_label.next_to(center, RIGHT)
        
        # Points on circumference
        A = circle.point_at_angle(PI/3)
        B = circle.point_at_angle(5*PI/3)
        C = circle.point_at_angle(PI)
        
        # Vertices
        dot_A = Dot(A, color=YELLOW)
        dot_B = Dot(B, color=YELLOW)
        dot_C = Dot(C, color=YELLOW)
        
        labels = [Text("A", font_size=20, color=YELLOW).next_to(dot_A, UP),
                  Text("B", font_size=20, color=YELLOW).next_to(dot_B, DOWN),
                  Text("C", font_size=20, color=YELLOW).next_to(dot_C, LEFT)]
        
        # Arcs
        arc_AC = Arc(radius=3, start_angle=5*PI/6, angle=PI/3, color=YELLOW)
        
        # Triangle
        triangle = Polygon(A, B, C, color=GREEN, fill_opacity=0.2)
        
        # Central angle
        central_angle = Angle(Line(center, A), Line(center, C), radius=1, color=ORANGE)
        central_label = Text("θ", font_size=20, color=ORANGE).move_to(center.get_center() + RIGHT * 0.5 + UP * 0.3)
        
        # Inscribed angle
        inscribed_angle = Angle(Line(C, A), Line(C, B), radius=0.5, color=RED)
        inscribed_label = Text("θ/2", font_size=18, color=RED).move_to((A + C) / 2 + UP * 0.3)
        
        self.add(circle, center, center_label, dot_A, dot_B, dot_C, *labels)
        self.add(triangle, central_angle, inscribed_angle, central_label, inscribed_label)
        
        # Theorem statement
        theorem = Tex("\\text{Inscribed angle} = \\frac{1}{2} \\times \\text{Central angle}", font_size=32)
        theorem.to_edge(DOWN)
        
        self.play(Write(theorem))
        
        self.wait(2)


class PythagoreanTheorem(Scene):
    """Visualize Pythagorean theorem with squares."""
    
    def construct(self):
        title = Text("Pythagorean Theorem", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Right triangle
        a, b, c = 3, 4, 5
        vertices = [ORIGIN, RIGHT * a, RIGHT * a + UP * b, UP * b]
        triangle = Polygon(*vertices, color=BLUE, fill_opacity=0.3)
        
        # Labels
        label_a = Text("a", font_size=24).next_to(triangle.get_edge_center(DOWN), DOWN)
        label_b = Text("b", font_size=24).next_to(triangle.get_edge_center(RIGHT), RIGHT)
        label_c = Text("c", font_size=24).move_to(triangle.get_center() + LEFT * 0.3 + DOWN * 0.3)
        
        self.add(triangle, label_a, label_b, label_c)
        
        # Squares on each side
        square_a = Square(side_length=a, color=BLUE, fill_opacity=0.3)
        square_a.move_to(triangle.get_edge_center(DOWN) + DOWN * a/2)
        
        square_b = Square(side_length=b, color=GREEN, fill_opacity=0.3)
        square_b.move_to(triangle.get_edge_center(RIGHT) + RIGHT * b/2)
        
        square_c = Square(side_length=c, color=RED, fill_opacity=0.3)
        # Rotate and position
        square_c.rotate(np.arctan(b/a) - PI/4)
        square_c.move_to(triangle.get_center() + (RIGHT + UP) * 0.5)
        
        self.add(square_a, square_b, square_c)
        
        # Equation
        equation = Tex("a^2 + b^2 = c^2", font_size=48, color=ORANGE)
        equation.to_edge(DOWN)
        
        self.play(Write(equation))
        
        self.wait(2)


class SimilarTriangles(Scene):
    """Demonstrate similar triangles properties."""
    
    def construct(self):
        title = Text("Similar Triangles", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Two similar triangles
        # Large triangle
        large_A = LEFT * 3 + DOWN * 1
        large_B = LEFT * 3 + UP * 2
        large_C = LEFT * 3 + RIGHT * 3
        
        large_tri = Polygon(large_A, large_B, large_C, color=BLUE, fill_opacity=0.3)
        
        # Small triangle (similar, half scale)
        small_A = RIGHT * 2 + DOWN * 0.5
        small_B = RIGHT * 2 + UP * 1
        small_C = RIGHT * 2 + RIGHT * 1
        
        small_tri = Polygon(small_A, small_B, small_C, color=GREEN, fill_opacity=0.3)
        
        self.add(large_tri, small_tri)
        
        # Labels
        labels_large = [Text("A", font_size=20, color=BLUE).next_to(large_A, DOWN),
                        Text("B", font_size=20, color=BLUE).next_to(large_B, UP),
                        Text("C", font_size=20, color=BLUE).next_to(large_C, RIGHT)]
        
        labels_small = [Text("A'", font_size=20, color=GREEN).next_to(small_A, DOWN),
                      Text("B'", font_size=20, color=GREEN).next_to(small_B, UP),
                      Text("C'", font_size=20, color=GREEN).next_to(small_C, RIGHT)]
        
        self.add(*labels_large, *labels_small)
        
        # Corresponding sides
        ratio = Tex("\\frac{AB}{A'B'} = \\frac{BC}{B'C'} = \\frac{CA}{C'A'} = k", font_size=32)
        ratio.to_edge(DOWN)
        
        self.play(Write(ratio))
        
        self.wait(2)


class PolygonInteriorAngles(Scene):
    """Show sum of interior angles formula."""
    
    def construct(self):
        title = Text("Polygon Interior Angles", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Show different polygons
        polygons_data = [
            (3, "Triangle", BLUE),
            (4, "Quadrilateral", GREEN),
            (5, "Pentagon", ORANGE),
            (6, "Hexagon", RED),
        ]
        
        polygons = []
        for i, (n, name, color) in enumerate(polygons_data):
            if n == 3:
                poly = Polygon(
                    LEFT * 2 + DOWN,
                    RIGHT * 2 + DOWN,
                    UP
                )
            elif n == 4:
                poly = Polygon(
                    LEFT * 1.5 + UP * 1.5,
                    RIGHT * 1.5 + UP * 1.5,
                    RIGHT * 1.5 + DOWN * 1.5,
                    LEFT * 1.5 + DOWN * 1.5
                )
            elif n == 5:
                angles = [i * 2 * PI / 5 for i in range(5)]
                points = [1.5 * np.array([np.cos(a), np.sin(a), 0]) for a in angles]
                poly = Polygon(*points)
            else:
                angles = [i * 2 * PI / 6 for i in range(6)]
                points = [1.5 * np.array([np.cos(a), np.sin(a), 0]) for a in angles]
                poly = Polygon(*points)
            
            poly.set_fill(color, opacity=0.3)
            poly.set_color(color)
            poly.move_to(LEFT * 4 + RIGHT * i * 2.5)
            polygons.append(poly)
            
            name_tex = Text(name, font_size=18, color=color)
            name_tex.next_to(poly, DOWN)
            self.add(name_tex)
            
            # Draw angles at vertices
            for j in range(n):
                self.add(Circle(radius=0.08, color=color).move_to(poly.get_vertices()[j]))
        
        self.add(*polygons)
        
        # Formula
        formula = Tex("(n-2) \\times 180^\\circ", font_size=36, color=YELLOW)
        formula.to_edge(DOWN)
        
        self.play(Write(formula))
        
        self.wait(2)


class ProofByInduction(Scene):
    """Visualize mathematical induction proof."""
    
    def construct(self):
        title = Text("Proof by Induction", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Base case
        base = Text("Base Case: Show true for n = 1", font_size=28, color=BLUE)
        base.to_edge(LEFT).shift(RIGHT * 1 + UP * 2)
        self.add(base)
        
        example1 = Tex("1 = \\frac{1(1+1)}{2} = 1", font_size=28)
        example1.next_to(base, DOWN)
        self.add(example1)
        
        # Inductive hypothesis
        hypothesis = Text("Inductive Hypothesis: Assume true for n = k", font_size=28, color=GREEN)
        hypothesis.next_to(base, DOWN, buff=1)
        self.add(hypothesis)
        
        formula1 = Tex("1 + 2 + 3 + ... + k = \\frac{k(k+1)}{2}", font_size=28)
        formula1.next_to(hypothesis, DOWN)
        self.add(formula1)
        
        # Inductive step
        step = Text("Inductive Step: Show true for n = k + 1", font_size=28, color=ORANGE)
        step.next_to(hypothesis, DOWN, buff=1)
        self.add(step)
        
        formula2 = Tex("1 + 2 + ... + k + (k+1) = \\frac{k(k+1)}{2} + (k+1)", font_size=26)
        formula2.next_to(step, DOWN)
        
        formula3 = Tex("= \\frac{(k+1)(k+2)}{2}", font_size=26, color=YELLOW)
        formula3.next_to(formula2, DOWN)
        
        self.add(formula2, formula3)
        
        # Conclusion
        conclusion = Text("✓ Therefore, true for all n ≥ 1", font_size=28, color=GREEN)
        conclusion.to_edge(DOWN)
        
        self.play(Write(conclusion))
        
        self.wait(2)


class AnglesAndArcs(Scene):
    """Visualize angle-arc relationships in circles."""
    
    def construct(self):
        title = Text("Angles & Arcs in Circles", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        circle = Circle(radius=3, color=BLUE, fill_opacity=0.1)
        center = Dot(color=RED)
        center_label = Text("O", font_size=24, color=RED).next_to(center, RIGHT)
        
        # Points
        A = circle.point_at_angle(0)
        B = circle.point_at_angle(PI/2)
        C = circle.point_at_angle(PI)
        
        dot_A = Dot(A, color=YELLOW)
        dot_B = Dot(B, color=YELLOW)
        dot_C = Dot(C, color=YELLOW)
        
        labels = [Text("A", font_size=20).next_to(dot_A, RIGHT),
                  Text("B", font_size=20).next_to(dot_B, UP),
                  Text("C", font_size=20).next_to(dot_C, LEFT)]
        
        # Central angle AOB
        central = Angle(Line(center, A), Line(center, B), radius=1, color=ORANGE)
        central_label = Text("Central angle", font_size=18, color=ORANGE).next_to(central, UP)
        
        # Inscribed angle ACB
        inscribed = Angle(Line(C, A), Line(C, B), radius=0.5, color=GREEN)
        inscribed_label = Text("Inscribed angle", font_size=18, color=GREEN).next_to(inscribed, DOWN)
        
        self.add(circle, center, center_label, dot_A, dot_B, dot_C, *labels)
        self.add(central, central_label, inscribed, inscribed_label)
        
        # Theorem
        theorem = Tex(
            "\\text{Central angle} = 2 \\times \\text{Inscribed angle}",
            font_size=32,
            color=ORANGE
        )
        theorem.to_edge(DOWN)
        
        self.play(Write(theorem))
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - CircleTheorem")
    print("  - PythagoreanTheorem")
    print("  - SimilarTriangles")
    print("  - PolygonInteriorAngles")
    print("  - ProofByInduction")
    print("  - AnglesAndArcs")
