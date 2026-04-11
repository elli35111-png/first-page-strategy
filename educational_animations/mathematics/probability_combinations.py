"""
Manim Template: Probability - Combinations & Permutations
==========================================================
Educational animations for counting principles.
Includes: Permutations, Combinations, Binomial theorem.

Usage:
    manim -ql probability_combinations.py SceneName
    manim -qm probability_combinations.py SceneName
"""

from manim import *
import numpy as np


class PermutationVisualization(Scene):
    """Visualize permutations with lock combinations."""
    
    def construct(self):
        title = Text("Permutations", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Lock with 3 dials, each 0-9
        formula = Tex("P(n,r) = \\frac{n!}{(n-r)!}", font_size=40, color=ORANGE)
        formula.to_edge(UP).shift(DOWN * 0.8)
        self.add(formula)
        
        # Show lock combination
        lock = VGroup()
        for i in range(3):
            dial = RoundedRectangle(
                Text(str(i * 3), font_size=32, color=BLUE),
                width=1, height=1.2,
                corner_radius=0.2,
                color=BLUE
            )
            dial.shift(RIGHT * i * 1.3)
            lock.add(dial)
        
        lock.move_to(LEFT * 2)
        lock_label = Text("3-digit lock", font_size=20)
        lock_label.next_to(lock, DOWN)
        
        self.add(lock, lock_label)
        
        # Count
        count = Tex("P(10,3) = 10 × 9 × 8 = 720", font_size=32, color=YELLOW)
        count.next_to(lock, RIGHT, buff=1)
        
        self.add(count)
        
        # Show the process
        for i, digit in enumerate([7, 2, 5]):
            lock[i].submobjects[0] = Text(str(digit), font_size=32, color=GREEN)
            self.play(lock[i].animate.shift(UP * 0.1), run_time=0.3)
            self.play(lock[i].animate.shift(DOWN * 0.1), run_time=0.3)
            if i < 2:
                self.wait(0.3)
        
        self.wait(2)


class CombinationVisualization(Scene):
    """Visualize combinations with team selection."""
    
    def construct(self):
        title = Text("Combinations", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        formula = Tex("C(n,r) = \\binom{n}{r} = \\frac{n!}{r!(n-r)!}", font_size=36, color=ORANGE)
        formula.to_edge(UP).shift(DOWN * 0.8)
        self.add(formula)
        
        # Example: choosing 2 from 4 people
        people = ["A", "B", "C", "D"]
        dots = []
        for i, name in enumerate(people):
            dot = Circle(radius=0.3, color=BLUE, fill_opacity=0.5)
            dot.move_to(LEFT * 3 + RIGHT * i * 1.2 + UP * 1.5)
            label = Text(name, font_size=20, color=WHITE)
            label.move_to(dot.get_center())
            dots.append((dot, label))
            self.add(dot, label)
        
        # Show all C(4,2) = 6 combinations
        combinations = [("A", "B"), ("A", "C"), ("A", "D"), ("B", "C"), ("B", "D"), ("C", "D")]
        
        for i, (p1, p2) in enumerate(combinations):
            pair_label = Text(f"{{{p1},{p2}}}", font_size=24, color=YELLOW)
            pair_label.move_to(LEFT * 2 + RIGHT * (i % 3) * 1.8 + DOWN * (i // 3) * 1)
            self.add(pair_label)
        
        result = Tex("C(4,2) = 6 ways", font_size=32, color=GREEN)
        result.to_edge(DOWN)
        
        self.play(Write(result))
        
        self.wait(2)


class BinomialTheorem(Scene):
    """Visualize the binomial theorem expansion."""
    
    def construct(self):
        title = Text("Binomial Theorem", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Pascal's triangle
        pascal = Text("Pascal's Triangle", font_size=28, color=ORANGE)
        pascal.to_edge(UP).shift(DOWN * 0.8)
        self.add(pascal)
        
        # Build Pascal's triangle
        rows = [
            [1],
            [1, 1],
            [1, 2, 1],
            [1, 3, 3, 1],
            [1, 4, 6, 4, 1],
        ]
        
        triangle = VGroup()
        for row_idx, row in enumerate(rows):
            for col_idx, val in enumerate(row):
                x = col_idx - row_idx / 2
                circle = Circle(radius=0.3, color=BLUE, fill_opacity=0.3)
                circle.move_to(LEFT * 3 + RIGHT * x * 1.2 + UP * (2 - row_idx * 0.8))
                label = Text(str(val), font_size=20)
                label.move_to(circle.get_center())
                triangle.add(circle, label)
        
        self.add(triangle)
        
        # Binomial expansion
        expansion = Tex("(a+b)^4 = a^4 + 4a^3b + 6a^2b^2 + 4ab^3 + b^4", font_size=32)
        expansion.to_edge(DOWN)
        
        self.play(Write(expansion))
        
        self.wait(2)


class BayesTheorem(Scene):
    """Visualize Bayes' theorem."""
    
    def construct(self):
        title = Text("Bayes' Theorem", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Formula
        formula = Tex(
            "P(A|B) = \\frac{P(B|A) \\cdot P(A)}{P(B)}",
            font_size=40,
            color=ORANGE
        )
        formula.move_to(UP * 2)
        frame = SurroundingRectangle(formula, color=ORANGE, buff=0.3)
        
        self.add(formula, frame)
        
        # Example: Medical test
        example_label = Text("Example: Medical Test", font_size=28)
        example_label.to_edge(LEFT).shift(RIGHT * 2 + UP * 1)
        self.add(example_label)
        
        # Tree diagram
        # P(Disease) = 1%, P(Positive|Disease) = 99%
        disease_circle = Circle(radius=0.4, color=RED, fill_opacity=0.3)
        disease_label = Text("Disease\n1%", font_size=16)
        disease_label.move_to(disease_circle.get_center())
        
        healthy_circle = Circle(radius=0.4, color=GREEN, fill_opacity=0.3)
        healthy_label = Text("Healthy\n99%", font_size=16)
        healthy_label.move_to(healthy_circle.get_center())
        
        disease_circle.to_edge(LEFT).shift(RIGHT * 2 + UP * 0.5)
        healthy_circle.to_edge(LEFT).shift(RIGHT * 2 + DOWN * 0.5)
        
        self.add(disease_circle, disease_label, healthy_circle, healthy_label)
        
        # Branches
        pos_disease = Arrow(disease_circle.get_right(), disease_circle.get_right() + RIGHT * 1.5, color=RED)
        pos_disease_label = Text("+\n99%", font_size=16, color=RED)
        pos_disease_label.next_to(pos_disease, UP)
        
        neg_disease = Arrow(disease_circle.get_right(), disease_circle.get_right() + RIGHT * 1.5 + DOWN * 0.8, color=BLUE)
        neg_disease_label = Text("-\n1%", font_size=16, color=BLUE)
        neg_disease_label.next_to(neg_disease, DOWN)
        
        pos_healthy = Arrow(healthy_circle.get_right(), healthy_circle.get_right() + RIGHT * 1.5, color=RED)
        pos_healthy_label = Text("+\n5%", font_size=16, color=RED)
        pos_healthy_label.next_to(pos_healthy, UP)
        
        neg_healthy = Arrow(healthy_circle.get_right(), healthy_circle.get_right() + RIGHT * 1.5 + DOWN * 0.8, color=BLUE)
        neg_healthy_label = Text("-\n95%", font_size=16, color=BLUE)
        neg_healthy_label.next_to(neg_healthy, DOWN)
        
        self.add(pos_disease, pos_disease_label, neg_disease, neg_disease_label)
        self.add(pos_healthy, pos_healthy_label, neg_healthy, neg_healthy_label)
        
        # Result
        result = Tex("P(Disease|+) = \\frac{0.99 \\times 0.01}{0.99 \\times 0.01 + 0.05 \\times 0.99} ≈ 16.7\\%", font_size=28)
        result.to_edge(DOWN)
        
        self.play(Write(result))
        
        self.wait(2)


class ConditionalProbability(Scene):
    """Visualize conditional probability with Venn diagrams."""
    
    def construct(self):
        title = Text("Conditional Probability", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Two events A and B
        # Circle A
        circle_A = Circle(radius=2, color=BLUE, fill_opacity=0.3)
        circle_A.move_to(LEFT * 1.5)
        
        circle_B = Circle(radius=2, color=RED, fill_opacity=0.3)
        circle_B.move_to(RIGHT * 1.5)
        
        label_A = Text("A", font_size=32, color=BLUE)
        label_A.next_to(circle_A, UP)
        
        label_B = Text("B", font_size=32, color=RED)
        label_B.next_to(circle_B, UP)
        
        self.add(circle_A, circle_B, label_A, label_B)
        
        # P(A|B) formula
        formula = Tex("P(A|B) = \\frac{P(A \\cap B)}{P(B)}", font_size=36, color=ORANGE)
        formula.to_edge(DOWN)
        
        self.play(Write(formula))
        
        self.wait(2)


class MontyHallProblem(Scene):
    """Visualize the Monty Hall problem."""
    
    def construct(self):
        title = Text("Monty Hall Problem", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Three doors
        doors = []
        for i in range(3):
            door = RoundedRectangle(
                Rectangle(width=1.5, height=2, color=BLUE),
                width=1.5, height=2,
                corner_radius=0.1,
                color=BLUE
            )
            door.shift(LEFT * 3 + RIGHT * i * 3)
            doors.append(door)
            
            label = Text(f"Door {i+1}", font_size=20)
            label.next_to(door, DOWN)
            self.add(door, label)
        
        # Prize behind door 2 (hidden initially)
        prize_door = 2
        
        instruction = Text("You choose Door 1. Host reveals Door 3 (goat).", font_size=24)
        instruction.to_edge(DOWN)
        
        self.play(Write(instruction))
        self.wait(1)
        
        # Show what's behind doors (after reveal)
        reveal_text = Text("Should you STAY or SWITCH?", font_size=28, color=YELLOW)
        reveal_text.next_to(instruction, DOWN)
        
        self.add(reveal_text)
        
        # Analysis
        analysis = Tex(
            "P(Switch) = \\frac{2}{3} \\quad P(Stay) = \\frac{1}{3}",
            font_size=32,
            color=ORANGE
        )
        analysis.to_edge(DOWN).shift(DOWN * 1)
        
        self.play(Write(analysis))
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - PermutationVisualization")
    print("  - CombinationVisualization")
    print("  - BinomialTheorem")
    print("  - BayesTheorem")
    print("  - ConditionalProbability")
    print("  - MontyHallProblem")
