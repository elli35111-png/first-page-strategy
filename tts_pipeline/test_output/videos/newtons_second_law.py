"""Newton's Second Law Animation - F = ma (No LaTeX Version)"""
from manim import *

class NewtonsSecondLawFma(Scene):
    def construct(self):
        # Title
        title = Text("Newton's Second Law", font_size=48, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        
        # Main formula using Text instead of Tex
        formula = Text("F = m x a", font_size=56, color=ORANGE)
        formula.move_to(UP * 1.5)
        self.play(Write(formula))
        self.wait(1)
        
        # Force arrow pushing a mass
        # Block (mass)
        block = Square(side_length=1.5, color=BLUE, fill_opacity=0.6)
        block.move_to(ORIGIN + DOWN * 0.5)
        mass_label = Text("Mass m", font_size=22, color=BLUE).next_to(block, UP)
        self.add(block, mass_label)
        
        # Force arrow
        force_arrow = Arrow(LEFT * 3, block.get_left(), buff=0, color=RED)
        force_label = Text("Force F", font_size=22, color=RED).next_to(force_arrow, UP)
        self.add(force_arrow, force_label)
        
        # Acceleration indicator (shows after force applied)
        accel_text = Text("a", font_size=20, color=YELLOW)
        accel_text.next_to(block, RIGHT)
        self.play(Write(accel_text))
        self.wait(1.5)
        
        # Show resulting motion
        for i in range(3):
            self.play(block.animate.shift(RIGHT * 0.4), run_time=0.25)
        self.wait(1)
        
        # Examples section
        examples_title = Text("Examples:", font_size=28, color=WHITE)
        examples_title.move_to(LEFT * 4 + UP * 0)
        self.play(Write(examples_title))
        
        # Example calculations
        ex1 = Text("F = 2kg x 3m/s^2 = 6N", font_size=24, color=YELLOW)
        ex2 = Text("F = 4kg x 2m/s^2 = 8N", font_size=24, color=GREEN)
        ex3 = Text("F = 8kg x 1m/s^2 = 8N", font_size=24, color=RED)
        
        ex1.move_to(LEFT * 4 + DOWN * 1.5)
        ex2.move_to(LEFT * 4 + DOWN * 2.2)
        ex3.move_to(LEFT * 4 + DOWN * 2.9)
        
        self.play(Write(ex1))
        self.wait(0.5)
        self.play(Write(ex2))
        self.wait(0.5)
        self.play(Write(ex3))
        self.wait(2)
        
        self.play(FadeOut(title, formula, block, mass_label, force_arrow, 
                         force_label, accel_text, examples_title, ex1, ex2, ex3))

class ForceAndAcceleration(Scene):
    """Visualize relationship between F, m, and a"""
    def construct(self):
        title = Text("Force and Acceleration", font_size=44, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        
        # Three scenarios showing proportionality
        
        # Scenario 1: Small mass, same force
        label1 = Text("m = 1kg", font_size=22, color=BLUE)
        label1.move_to(LEFT * 5 + UP * 1)
        self.play(Write(label1))
        
        block1 = Square(side_length=0.6, color=BLUE, fill_opacity=0.5)
        block1.move_to(LEFT * 5)
        self.add(block1)
        
        arrow1 = Arrow(LEFT * 7, block1.get_left(), buff=0, color=RED)
        force1 = Text("F", font_size=18, color=RED).next_to(arrow1, UP)
        self.add(arrow1, force1)
        
        # Show big acceleration
        accel1 = Text("a = large", font_size=18, color=GREEN)
        accel1.next_to(block1, RIGHT)
        self.play(Write(accel1))
        self.wait(0.5)
        
        # Scenario 2: Medium mass
        label2 = Text("m = 3kg", font_size=22, color=ORANGE)
        label2.move_to(ORIGIN + UP * 1)
        self.play(Write(label2))
        
        block2 = Square(side_length=1, color=ORANGE, fill_opacity=0.5)
        block2.move_to(ORIGIN)
        self.add(block2)
        
        arrow2 = Arrow(LEFT * 3, block2.get_left(), buff=0, color=RED)
        force2 = Text("F", font_size=18, color=RED).next_to(arrow2, UP)
        self.add(arrow2, force2)
        
        accel2 = Text("a = medium", font_size=18, color=YELLOW)
        accel2.next_to(block2, RIGHT)
        self.play(Write(accel2))
        self.wait(0.5)
        
        # Scenario 3: Large mass
        label3 = Text("m = 6kg", font_size=22, color=RED)
        label3.move_to(RIGHT * 4 + UP * 1)
        self.play(Write(label3))
        
        block3 = Square(side_length=1.5, color=RED, fill_opacity=0.5)
        block3.move_to(RIGHT * 4)
        self.add(block3)
        
        arrow3 = Arrow(RIGHT * 2, block3.get_left(), buff=0, color=RED)
        force3 = Text("F", font_size=18, color=RED).next_to(arrow3, UP)
        self.add(arrow3, force3)
        
        accel3 = Text("a = small", font_size=18, color=ORANGE)
        accel3.next_to(block3, RIGHT)
        self.play(Write(accel3))
        self.wait(2)
        
        # Conclusion
        conclusion = Text("Same Force -> Larger mass = Smaller acceleration", font_size=24, color=WHITE)
        conclusion.move_to(DOWN * 3)
        self.play(Write(conclusion))
        self.wait(2)
        
        self.play(FadeOut(title, label1, label2, label3, block1, block2, block3,
                         arrow1, arrow2, arrow3, force1, force2, force3,
                         accel1, accel2, accel3, conclusion))

if __name__ == "__main__":
    pass
