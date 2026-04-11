"""
Manim Template: Physics - Newton's Laws
=======================================
Educational animations for Newton's laws of motion.
Includes: F=ma, action-reaction, friction forces.

Usage:
    manim -ql physics_newtons_laws.py SceneName
    manim -qm physics_newtons_laws.py SceneName
"""

from manim import *
import numpy as np


class NewtonsSecondLaw(Scene):
    """Visualize Newton's second law F = ma."""
    
    def construct(self):
        title = Text("Newton's Second Law", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Main formula
        formula = Tex("F = ma", font_size=60, color=ORANGE)
        formula.move_to(UP * 1.5)
        
        frame = SurroundingRectangle(formula, color=ORANGE, buff=0.3)
        self.add(formula, frame)
        
        # Three scenarios side by side
        scenarios = [
            ("m = 2kg", "a = 3m/s²", "F = 6N", BLUE),
            ("m = 4kg", "a = 2m/s²", "F = 8N", GREEN),
            ("m = 8kg", "a = 1m/s²", "F = 8N", RED),
        ]
        
        boxes = []
        for i, (mass, accel, force, color) in enumerate(scenarios):
            box = RoundedRectangle(
                Group(
                    Tex(mass, font_size=24, color=color),
                    Tex(accel, font_size=24, color=color),
                    Tex(force, font_size=28, color=YELLOW)
                ).arrange(DOWN, buff=0.3),
                width=2.5, height=2.5,
                corner_radius=0.2,
                color=color
            )
            box.move_to(LEFT * 4 + RIGHT * i * 3)
            boxes.append(box)
        
        for box in boxes:
            self.play(FadeIn(box), run_time=0.5)
        
        self.wait(2)


class ForceDiagram(Scene):
    """Create a free body diagram."""
    
    def construct(self):
        title = Text("Free Body Diagram", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Block on inclined plane
        plane_angle = 30 * DEGREES
        
        # Inclined plane
        plane = Polygon(
            ORIGIN,
            RIGHT * 8,
            RIGHT * 8 + UP * 4.6
        )
        plane.set_fill(GREY, opacity=0.3)
        plane.set_color(GREY)
        
        # Block
        block = Square(side_length=0.8, color=BLUE, fill_opacity=0.5)
        block.rotate(-plane_angle)
        block.move_to(RIGHT * 4 + UP * 2.3)
        
        self.add(plane, block)
        
        # Forces
        # Weight (mg) - straight down
        weight_vec = Arrow(
            block.get_center(),
            block.get_center() + DOWN * 1.5,
            buff=0,
            color=RED
        )
        weight_label = Text("W = mg", font_size=20, color=RED)
        weight_label.next_to(weight_vec, LEFT)
        
        # Normal force (perpendicular to plane)
        normal_vec = Arrow(
            block.get_center(),
            block.get_center() + rotate_vector(DOWN, -plane_angle),
            buff=0,
            color=BLUE
        )
        normal_label = Text("N", font_size=20, color=BLUE)
        normal_label.next_to(normal_vec, RIGHT)
        
        # Friction (parallel to plane, up)
        friction_vec = Arrow(
            block.get_center(),
            block.get_center() + 0.8 * np.array([np.cos(plane_angle), np.sin(plane_angle), 0]),
            buff=0,
            color=GREEN
        )
        friction_label = Text("f", font_size=20, color=GREEN)
        friction_label.next_to(friction_vec, UP + LEFT)
        
        self.add(weight_vec, weight_label, normal_vec, normal_label, friction_vec, friction_label)
        
        # Component of weight along plane
        weight_comp = Tex("mg\\sin\\theta", font_size=20, color=RED)
        weight_comp.next_to(block.get_center() + RIGHT * 0.5, DOWN)
        
        self.play(Write(weight_comp))
        
        self.wait(2)


class ActionReaction(Scene):
    """Demonstrate Newton's third law."""
    
    def construct(self):
        title = Text("Newton's Third Law", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Two blocks
        block1 = Square(side_length=1, color=BLUE, fill_opacity=0.5)
        block2 = Square(side_length=1, color=RED, fill_opacity=0.5)
        
        block1.move_to(LEFT * 2)
        block2.move_to(RIGHT * 2)
        
        self.add(block1, block2)
        
        # Labels
        label1 = Text("Mass m₁", font_size=20, color=BLUE).next_to(block1, UP)
        label2 = Text("Mass m₂", font_size=20, color=RED).next_to(block2, UP)
        
        self.add(label1, label2)
        
        # Action-reaction pair
        arrow1 = Arrow(block1.get_right(), block2.get_left(), buff=0.5, color=YELLOW)
        arrow2 = Arrow(block2.get_left(), block1.get_right(), buff=0.5, color=YELLOW)
        
        label_action = Text("F₁₂", font_size=24, color=YELLOW)
        label_action.next_to(arrow1, UP)
        
        label_reaction = Text("F₂₁", font_size=24, color=YELLOW)
        label_reaction.next_to(arrow2, DOWN)
        
        self.add(arrow1, arrow2, label_action, label_reaction)
        
        # Statement
        statement = Tex("F_{12} = -F_{21}", font_size=40, color=ORANGE)
        statement.to_edge(DOWN)
        
        self.play(Write(statement))
        
        self.wait(2)


class FrictionForces(Scene):
    """Compare static and kinetic friction."""
    
    def construct(self):
        title = Text("Friction Forces", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Ground
        ground = Rectangle(width=12, height=0.5, color=GREEN, fill_opacity=0.3)
        ground.move_to(DOWN * 2)
        
        # Block
        block = Square(side_length=1, color=BLUE, fill_opacity=0.5)
        block.move_to(ORIGIN + DOWN * 1.5)
        
        self.add(ground, block)
        
        # Forces
        normal = Arrow(block.get_top(), block.get_top() + UP * 1.5, buff=0, color=BLUE)
        normal_label = Text("N", font_size=20, color=BLUE).next_to(normal, RIGHT)
        
        weight = Arrow(block.get_center(), block.get_center() + DOWN * 1.5, buff=0, color=RED)
        weight_label = Text("mg", font_size=20, color=RED).next_to(weight, RIGHT)
        
        self.add(normal, normal_label, weight, weight_label)
        
        # Friction comparison
        formula1 = Tex("f_s \\leq \\mu_s N", font_size=32, color=ORANGE)
        formula2 = Tex("f_k = \\mu_k N", font_size=32, color=GREEN)
        
        formula1.to_edge(LEFT).shift(RIGHT * 1 + UP * 1.5)
        formula2.to_edge(LEFT).shift(RIGHT * 1 + UP * 0.8)
        
        self.add(formula1, formula2)
        
        # Legend
        legend = Group(
            Line(color=BLUE), Text("Normal", font_size=18),
            Line(color=RED), Text("Weight", font_size=18),
            Line(color=ORANGE), Text("Static friction", font_size=18),
            Line(color=GREEN), Text("Kinetic friction", font_size=18),
        ).arrange(RIGHT, buff=0.2)
        legend.to_edge(DOWN)
        
        self.add(legend)
        
        self.wait(2)


class CircularMotionForce(Scene):
    """Show centripetal force in circular motion."""
    
    def construct(self):
        title = Text("Centripetal Force", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Center point
        center = Dot(color=RED)
        center_label = Text("Center", font_size=20, color=RED)
        center_label.next_to(center, LEFT)
        
        # Circular path
        path = Circle(radius=2, color=GREY, stroke_opacity=0.3)
        
        # Object on path
        obj = Circle(radius=0.2, color=BLUE, fill_opacity=1)
        
        # Radius line
        radius_line = Line(ORIGIN, RIGHT * 2, color=YELLOW)
        
        self.add(path, center, center_label)
        
        # Animate rotation
        for angle in np.linspace(0, 2*PI, 60):
            obj.move_to(np.array([np.cos(angle), np.sin(angle), 0]) * 2)
            radius_line.become(Line(ORIGIN, obj.get_center(), color=YELLOW))
            self.add(radius_line)
            
            # Velocity vector (tangent)
            vel = rotate_vector(obj.get_center(), PI/2)
            vel_vec = Arrow(obj.get_center(), obj.get_center() + vel * 0.3, buff=0, color=GREEN)
            
            # Centripetal force (toward center)
            centrip = Arrow(obj.get_center(), obj.get_center() - obj.get_center() * 0.3, buff=0, color=RED)
            
            if angle > 0:
                self.remove(vel_vec, centrip)
            
            self.add(vel_vec, centrip)
            self.wait(0.02)
        
        # Formula
        formula = Tex("F_c = \\frac{mv^2}{r}", font_size=40, color=ORANGE)
        formula.to_edge(DOWN)
        
        self.play(Write(formula))
        
        self.wait(2)


class MomentumConservation(Scene):
    """Show conservation of momentum in collisions."""
    
    def construct(self):
        title = Text("Conservation of Momentum", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Before collision
        before_label = Text("Before", font_size=28, color=YELLOW)
        before_label.to_edge(LEFT).shift(RIGHT * 2 + UP * 1.5)
        
        block1 = Square(side_length=0.8, color=BLUE, fill_opacity=0.5)
        block2 = Square(side_length=0.6, color=RED, fill_opacity=0.5)
        
        block1.move_to(LEFT * 3)
        block2.move_to(LEFT * 0.5)
        
        v1_label = Tex("v_1 = 4 m/s", font_size=18, color=BLUE).next_to(block1, UP)
        v2_label = Tex("v_2 = -2 m/s", font_size=18, color=RED).next_to(block2, UP)
        
        self.add(before_label, block1, block2, v1_label, v2_label)
        
        # Arrows showing velocity
        arrow1 = Arrow(block1.get_right(), block1.get_right() + RIGHT * 1.5, buff=0, color=BLUE)
        arrow2 = Arrow(block2.get_left(), block2.get_left() + LEFT * 0.8, buff=0, color=RED)
        
        self.add(arrow1, arrow2)
        
        # Momentum
        p_initial = Tex("p_{total} = m_1(4) + m_2(-2) = 2(4) + 1.5(-2) = 5", font_size=24)
        p_initial.to_edge(DOWN)
        
        self.play(Write(p_initial))
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - NewtonsSecondLaw")
    print("  - ForceDiagram")
    print("  - ActionReaction")
    print("  - FrictionForces")
    print("  - CircularMotionForce")
    print("  - MomentumConservation")
