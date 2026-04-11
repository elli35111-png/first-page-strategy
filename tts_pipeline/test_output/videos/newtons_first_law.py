"""Newton's First Law Animation - No LaTeX Version"""
from manim import *

class NewtonsFirstLaw(Scene):
    def construct(self):
        # Title
        title = Text("Newton's First Law", font_size=48, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        
        # Subtitle
        subtitle = Text("An object at rest stays at rest,\nan object in motion stays in motion", font_size=24, color=WHITE)
        subtitle.move_to(UP * 2.5)
        self.play(Write(subtitle))
        self.wait(1)
        
        # Ground/surface
        ground = Rectangle(width=14, height=0.3, color=GREEN, fill_opacity=0.5)
        ground.move_to(DOWN * 2.5)
        self.add(ground)
        
        # Block at rest
        block = Square(side_length=1.2, color=BLUE, fill_opacity=0.6)
        block.move_to(LEFT * 4 + DOWN * 1.8)
        block_label = Text("Mass m", font_size=20, color=BLUE).next_to(block, UP)
        self.add(block, block_label)
        
        # Velocity arrow (zero velocity - no arrow initially shown, text indicator)
        velocity_text = Text("v = 0", font_size=20, color=YELLOW).next_to(block, RIGHT)
        self.play(Write(velocity_text))
        self.wait(1.5)
        
        # Fade out first block
        self.play(FadeOut(block, block_label, velocity_text))
        
        # Second scenario: Object in motion
        title2 = Text("Inertia of Motion", font_size=36, color=ORANGE)
        title2.move_to(LEFT * 4 + UP * 1)
        self.play(Write(title2))
        
        # Moving block
        moving_block = Square(side_length=1.2, color=RED, fill_opacity=0.6)
        moving_block.move_to(LEFT * 5 + DOWN * 1.8)
        moving_label = Text("Mass m", font_size=20, color=RED).next_to(moving_block, UP)
        self.add(moving_block, moving_label)
        
        # Velocity arrow showing constant velocity
        velocity_arrow = Arrow(moving_block.get_right(), moving_block.get_right() + RIGHT * 1.5, buff=0, color=GREEN)
        velocity_label = Text("v = constant", font_size=20, color=GREEN).next_to(velocity_arrow, UP)
        self.add(velocity_arrow, velocity_label)
        
        # No friction text
        no_friction = Text("No friction", font_size=18, color=YELLOW).next_to(moving_block, DOWN)
        self.play(Write(no_friction))
        self.wait(1.5)
        
        # Show object continues moving (animate a bit)
        for i in range(3):
            self.play(moving_block.animate.shift(RIGHT * 0.5), run_time=0.3)
        self.wait(1)
        
        # Key principle
        principle = Text("Continues with constant velocity", font_size=28, color=WHITE)
        principle.move_to(DOWN * 3.5)
        self.play(Write(principle))
        self.wait(2)
        
        self.play(FadeOut(title, subtitle, title2, ground, moving_block, moving_label, 
                         velocity_arrow, velocity_label, no_friction, principle))

class NewtonsFirstLawDemo(Scene):
    """Demo showing both scenarios"""
    def construct(self):
        title = Text("Newton's First Law: Inertia", font_size=44, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        
        # Two scenarios side by side
        # Left: At rest
        rest_label = Text("At Rest", font_size=28, color=BLUE)
        rest_label.move_to(LEFT * 4 + UP * 1.5)
        self.play(Write(rest_label))
        
        rest_block = Square(side_length=1, color=BLUE, fill_opacity=0.5)
        rest_block.move_to(LEFT * 4 + DOWN * 1.5)
        rest_text = Text("v = 0", font_size=18, color=YELLOW).next_to(rest_block, RIGHT)
        self.add(rest_block, rest_text)
        
        # Right: In motion
        motion_label = Text("In Motion", font_size=28, color=RED)
        motion_label.move_to(RIGHT * 4 + UP * 1.5)
        self.play(Write(motion_label))
        
        motion_block = Square(side_length=1, color=RED, fill_opacity=0.5)
        motion_block.move_to(RIGHT * 4 + DOWN * 1.5)
        motion_arrow = Arrow(motion_block.get_right(), motion_block.get_right() + RIGHT * 1, buff=0, color=GREEN)
        motion_text = Text("v = const", font_size=18, color=GREEN).next_to(motion_arrow, UP)
        self.add(motion_block, motion_arrow, motion_text)
        
        # Ground
        ground = Rectangle(width=14, height=0.2, color=GREEN, fill_opacity=0.3)
        ground.move_to(DOWN * 2.2)
        self.add(ground)
        
        self.wait(2)
        
        # Conclusion
        conclusion = Text("Without external forces, motion state persists", font_size=24, color=WHITE)
        conclusion.move_to(DOWN * 3.5)
        self.play(Write(conclusion))
        self.wait(2)
        
        self.play(FadeOut(title, rest_label, motion_label, ground, 
                         rest_block, motion_block, motion_arrow,
                         rest_text, motion_text, conclusion))

if __name__ == "__main__":
    pass
