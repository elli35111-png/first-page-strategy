"""
Manim Template: Physics - Electric Fields & Circuits
=====================================================
Educational animations for E&M concepts.
Includes: Electric fields, Ohm's law, Kirchhoff's laws.

Usage:
    manim -ql physics_em.py SceneName
    manim -qm physics_em.py SceneName
"""

from manim import *
import numpy as np


class ElectricFieldLines(Scene):
    """Visualize electric field lines around charges."""
    
    def construct(self):
        title = Text("Electric Field Lines", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Positive charge
        pos_charge = Circle(radius=0.3, color=RED, fill_opacity=1)
        pos_label = Text("+", font_size=32, color=WHITE)
        pos_label.move_to(pos_charge.get_center())
        
        pos_group = Group(pos_charge, pos_label)
        pos_group.move_to(LEFT * 2)
        
        # Negative charge
        neg_charge = Circle(radius=0.3, color=BLUE, fill_opacity=1)
        neg_label = Text("-", font_size=32, color=WHITE)
        neg_label.move_to(neg_charge.get_center())
        
        neg_group = Group(neg_charge, neg_label)
        neg_group.move_to(RIGHT * 2)
        
        # Field lines (arrows from + to -)
        num_lines = 8
        for i in range(num_lines):
            angle = (i / num_lines) * 2 * PI
            start_offset = 0.5 * np.array([np.cos(angle), np.sin(angle), 0])
            
            # Line from positive charge
            start = pos_charge.get_center() + start_offset
            end = pos_charge.get_center() + 2 * np.array([np.cos(angle), np.sin(angle), 0])
            
            arrow = Arrow(start, end, buff=0, color=RED, stroke_opacity=0.6)
            self.add(arrow)
        
        # Field lines toward negative charge
        for i in range(num_lines):
            angle = (i / num_lines) * 2 * PI + PI/num_lines
            end_offset = 0.5 * np.array([np.cos(angle), np.sin(angle), 0])
            
            end = neg_charge.get_center() - start_offset
            start = neg_charge.get_center() - 2 * np.array([np.cos(angle), np.sin(angle), 0])
            
            arrow = Arrow(start, end, buff=0, color=BLUE, stroke_opacity=0.6)
            self.add(arrow)
        
        self.add(pos_group, neg_group)
        
        # Explanation
        explanation = Text("Field lines point from + to - charge", font_size=24, color=YELLOW)
        explanation.to_edge(DOWN)
        
        self.play(Write(explanation))
        
        self.wait(2)


class OhmsLaw(Scene):
    """Visualize Ohm's law V = IR."""
    
    def construct(self):
        title = Text("Ohm's Law", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Triangle
        triangle = Polygon(
            LEFT * 2 + DOWN,
            LEFT * 2 + UP,
            RIGHT * 2
        )
        triangle.set_fill(GREEN, opacity=0.3)
        triangle.set_color(GREEN)
        
        # Labels on triangle vertices
        V_label = Text("V", font_size=28, color=RED).move_to(LEFT * 2.3 + UP * 0.3)
        I_label = Text("I", font_size=28, color=BLUE).move_to(LEFT * 2.3 + DOWN * 0.3)
        R_label = Text("R", font_size=28, color=YELLOW).move_to(RIGHT * 1.8)
        
        self.add(triangle, V_label, I_label, R_label)
        
        # Formula
        formula = Tex("V = IR", font_size=48, color=ORANGE)
        formula.to_edge(UP).shift(DOWN * 0.8)
        
        self.play(Write(formula))
        
        # Three scenarios
        scenarios = [
            ("V = 10V", "R = 5Ω", "I = 2A", BLUE),
            ("V = 10V", "R = 10Ω", "I = 1A", GREEN),
            ("V = 20V", "R = 5Ω", "I = 4A", RED),
        ]
        
        for i, (v, r, current, color) in enumerate(scenarios):
            box = VGroup(
                Text(v, font_size=24, color=RED),
                Text(r, font_size=24, color=YELLOW),
                Text(current, font_size=24, color=color)
            ).arrange(DOWN, buff=0.3)
            
            box.move_to(LEFT * 4 + RIGHT * i * 3 + DOWN * 1.5)
            
            self.play(FadeIn(box), run_time=0.5)
        
        self.wait(2)


class SeriesResistors(Scene):
    """Visualize resistors in series."""
    
    def construct(self):
        title = Text("Resistors in Series", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Circuit diagram
        # Power source
        battery = Rectangle(width=0.8, height=1.5, color=RED, fill_opacity=0.3)
        battery_label = Text("V", font_size=24, color=RED)
        battery_label.move_to(battery.get_center())
        
        # Resistors
        R1 = Rectangle(width=1, height=0.5, color=BLUE, fill_opacity=0.3)
        R1_label = Text("R₁", font_size=20, color=BLUE).next_to(R1, UP)
        
        R2 = Rectangle(width=1, height=0.5, color=GREEN, fill_opacity=0.3)
        R2_label = Text("R₂", font_size=20, color=GREEN).next_to(R2, UP)
        
        R3 = Rectangle(width=1, height=0.5, color=ORANGE, fill_opacity=0.3)
        R3_label = Text("R₃", font_size=20, color=ORANGE).next_to(R3, UP)
        
        # Wires
        wire_color = WHITE
        
        wire1 = Line(LEFT * 4 + UP * 1, LEFT * 2 + UP * 1, color=wire_color)
        wire2 = Line(LEFT * 2 + UP * 1, LEFT * 2 + DOWN * 0.5, color=wire_color)
        wire3 = Line(LEFT * 2 + DOWN * 0.5, R1.get_left() + LEFT * 0.3, color=wire_color)
        
        wire4 = Line(R1.get_right() + RIGHT * 0.3, R2.get_left() + LEFT * 0.3, color=wire_color)
        wire5 = Line(R2.get_right() + RIGHT * 0.3, R3.get_left() + LEFT * 0.3, color=wire_color)
        
        wire6 = Line(R3.get_right() + RIGHT * 0.3, RIGHT * 2, color=wire_color)
        wire7 = Line(RIGHT * 2, RIGHT * 2 + DOWN * 2, color=wire_color)
        wire8 = Line(RIGHT * 2 + DOWN * 2, LEFT * 4 + DOWN * 2, color=wire_color)
        wire9 = Line(LEFT * 4 + DOWN * 2, LEFT * 4 + UP * 1, color=wire_color)
        
        # Position elements
        battery.move_to(LEFT * 3 + ORIGIN)
        R1.move_to(LEFT * 0.5 + UP * 0.5)
        R2.move_to(RIGHT * 0.5 + UP * 0.5)
        R3.move_to(RIGHT * 2 + UP * 0.5)
        
        self.add(battery, battery_label, R1, R1_label, R2, R2_label, R3, R3_label)
        self.add(wire1, wire2, wire3, wire4, wire5, wire6, wire7, wire8, wire9)
        
        # Formula
        formula = Tex("R_{total} = R_1 + R_2 + R_3", font_size=32, color=YELLOW)
        formula.to_edge(DOWN)
        
        self.play(Write(formula))
        
        self.wait(2)


class ParallelResistors(Scene):
    """Visualize resistors in parallel."""
    
    def construct(self):
        title = Text("Resistors in Parallel", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Junction points
        junction_top = Circle(radius=0.1, color=WHITE)
        junction_bottom = Circle(radius=0.1, color=WHITE)
        
        junction_top.move_to(LEFT * 2 + UP * 1.5)
        junction_bottom.move_to(LEFT * 2 + DOWN * 1.5)
        
        # Horizontal wire
        wire_horiz = Line(junction_top, junction_top + RIGHT * 5, color=WHITE)
        wire_horiz2 = Line(junction_bottom, junction_bottom + RIGHT * 5, color=WHITE)
        
        # Vertical branches
        def draw_resistor_branch(x_pos, color):
            wire_down = Line(junction_top, junction_top + DOWN * 0.5 + LEFT * 0 + RIGHT * x_pos, color=WHITE)
            resistor = Rectangle(width=0.8, height=0.4, color=color, fill_opacity=0.3)
            resistor.move_to(wire_down.get_end() + DOWN * 0.5)
            wire_up = Line(resistor.get_bottom(), junction_bottom, color=WHITE)
            return wire_down, resistor, wire_up
        
        # R1 branch
        r1 = Rectangle(width=0.8, height=0.4, color=BLUE, fill_opacity=0.3)
        r1.move_to(ORIGIN + UP * 1.5 + LEFT * 0.5)
        wire_r1_top = Line(junction_top, r1.get_top() + UP * 0.2, color=WHITE)
        wire_r1_bot = Line(r1.get_bottom() + DOWN * 0.2, junction_bottom, color=WHITE)
        
        # R2 branch
        r2 = Rectangle(width=0.8, height=0.4, color=GREEN, fill_opacity=0.3)
        r2.move_to(ORIGIN + UP * 1.5 + RIGHT * 1.5)
        wire_r2_top = Line(junction_top, r2.get_top() + UP * 0.2, color=WHITE)
        wire_r2_bot = Line(r2.get_bottom() + DOWN * 0.2, junction_bottom, color=WHITE)
        
        # R3 branch
        r3 = Rectangle(width=0.8, height=0.4, color=ORANGE, fill_opacity=0.3)
        r3.move_to(ORIGIN + UP * 1.5 + RIGHT * 3.5)
        wire_r3_top = Line(junction_top, r3.get_top() + UP * 0.2, color=WHITE)
        wire_r3_bot = Line(r3.get_bottom() + DOWN * 0.2, junction_bottom, color=WHITE)
        
        # Labels
        label_r1 = Text("R₁", font_size=20, color=BLUE).next_to(r1, LEFT)
        label_r2 = Text("R₂", font_size=20, color=GREEN).next_to(r2, LEFT)
        label_r3 = Text("R₃", font_size=20, color=ORANGE).next_to(r3, LEFT)
        
        self.add(junction_top, junction_bottom)
        self.add(wire_horiz, wire_horiz2)
        self.add(r1, r2, r3, label_r1, label_r2, label_r3)
        self.add(wire_r1_top, wire_r1_bot, wire_r2_top, wire_r2_bot, wire_r3_top, wire_r3_bot)
        
        # Formula
        formula = Tex("\\frac{1}{R_{total}} = \\frac{1}{R_1} + \\frac{1}{R_2} + \\frac{1}{R_3}", font_size=28, color=YELLOW)
        formula.to_edge(DOWN)
        
        self.play(Write(formula))
        
        self.wait(2)


class CapacitorCharge(Scene):
    """Visualize charging a capacitor."""
    
    def construct(self):
        title = Text("Capacitor Charging", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Circuit with capacitor
        # Battery
        battery = Rectangle(width=0.8, height=1.5, color=RED, fill_opacity=0.3)
        battery_label = Text("V", font_size=24, color=RED).move_to(battery.get_center())
        
        # Capacitor plates
        plate_top = Rectangle(width=1.5, height=0.3, color=BLUE, fill_opacity=0.5)
        plate_bottom = Rectangle(width=1.5, height=0.3, color=ORANGE, fill_opacity=0.5)
        
        plate_top.move_to(RIGHT * 2 + UP * 0.75)
        plate_bottom.move_to(RIGHT * 2 + DOWN * 0.75)
        
        # Charge buildup animation
        for i in range(10):
            charge_height = 0.1 + i * 0.05
            charge_top = Rectangle(width=1.4, height=charge_height, color=YELLOW, fill_opacity=0.5)
            charge_top.move_to(plate_top.get_center() + DOWN * (charge_height/2 + 0.15))
            
            charge_bot = Rectangle(width=1.4, height=charge_height, color=YELLOW, fill_opacity=0.5)
            charge_bot.move_to(plate_bottom.get_center() + UP * (charge_height/2 + 0.15))
            
            if i > 0:
                self.remove(prev_top, prev_bot)
            
            self.add(charge_top, charge_bot)
            prev_top, prev_bot = charge_top, charge_bot
            
            self.wait(0.2)
        
        # Formula
        formula = Tex("Q = CV", font_size=40, color=ORANGE)
        formula.to_edge(DOWN)
        
        self.play(Write(formula))
        
        self.wait(2)


class KirchhoffsVoltageLaw(Scene):
    """Demonstrate Kirchhoff's voltage law."""
    
    def construct(self):
        title = Text("Kirchhoff's Voltage Law", font_size=40)
        title.to_edge(UP)
        self.add(title)
        
        # Loop circuit
        # Draw a simple loop
        loop = Ellipse(width=8, height=4, color=WHITE, stroke_opacity=0.5)
        
        # Label
        label_loop = Text("Loop ABCD", font_size=24, color=YELLOW)
        label_loop.next_to(loop, UP)
        
        self.add(loop, label_loop)
        
        # Voltage rises and drops
        elements = [
            ("Battery", "V = +12V", RED, LEFT * 3 + UP * 0.5),
            ("R₁", "V = -4V", BLUE, RIGHT * 0.5 + UP * 1.5),
            ("R₂", "V = -5V", GREEN, RIGHT * 2.5 + UP * 1.5),
            ("R₃", "V = -3V", ORANGE, RIGHT * 3.5 + DOWN * 0.5),
        ]
        
        for name, voltage, color, pos in elements:
            box = RoundedRectangle(
                Group(
                    Text(name, font_size=20, color=color),
                    Text(voltage, font_size=18, color=WHITE)
                ).arrange(DOWN, buff=0.1),
                width=1.5, height=1,
                corner_radius=0.1,
                color=color
            )
            box.move_to(pos)
            self.add(box)
        
        # Sum equation
        equation = Tex("\\sum V = 12 - 4 - 5 - 3 = 0", font_size=32, color=YELLOW)
        equation.to_edge(DOWN)
        
        # Law statement
        law = Tex("\\text{KVL: } \\sum V_{rise} = \\sum V_{drop}", font_size=28, color=GREEN)
        law.next_to(equation, DOWN)
        
        self.play(Write(equation), Write(law))
        
        self.wait(2)


class ElectricFieldStrength(Scene):
    """Visualize electric field strength E = F/q."""
    
    def construct(self):
        title = Text("Electric Field Strength", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        formula = Tex("E = \\frac{F}{q}", font_size=48, color=ORANGE)
        formula.move_to(UP * 1.5)
        self.add(formula)
        
        # Charge in field
        charge = Circle(radius=0.2, color=BLUE, fill_opacity=1)
        charge.move_to(ORIGIN)
        charge_label = Text("+q", font_size=20).next_to(charge, RIGHT)
        
        # Field lines
        for y_offset in [-0.5, 0, 0.5]:
            field_line = Arrow(
                LEFT * 3 + UP * y_offset,
                RIGHT * 3 + UP * y_offset,
                buff=0,
                color=YELLOW
            )
            self.add(field_line)
        
        self.add(charge, charge_label)
        
        # Force on charge
        force_arrow = Arrow(charge.get_center(), charge.get_center() + RIGHT * 1.5, buff=0, color=RED)
        force_label = Text("F", font_size=20, color=RED).next_to(force_arrow, UP)
        
        self.add(force_arrow, force_label)
        
        # Unit
        unit = Tex("E \\text{ has units of } N/C \\text{ or } V/m", font_size=24, color=GREEN)
        unit.to_edge(DOWN)
        
        self.play(Write(unit))
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - ElectricFieldLines")
    print("  - OhmsLaw")
    print("  - SeriesResistors")
    print("  - ParallelResistors")
    print("  - CapacitorCharge")
    print("  - KirchhoffsVoltageLaw")
    print("  - ElectricFieldStrength")
