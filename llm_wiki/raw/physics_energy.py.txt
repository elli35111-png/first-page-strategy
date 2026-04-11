"""
Manim Template: Physics - Energy and Work
=========================================
Educational animations for work, kinetic energy, potential energy.
Includes: Energy conservation, work-energy theorem.

Usage:
    manim -ql physics_energy.py SceneName
    manim -qm physics_energy.py SceneName
"""

from manim import *
import numpy as np


class KineticEnergyVisualization(Scene):
    """Visualize kinetic energy with moving objects."""
    
    def construct(self):
        title = Text("Kinetic Energy", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Formula
        formula = Tex("KE = \\frac{1}{2}mv^2", font_size=48, color=ORANGE)
        formula.move_to(UP * 1.5)
        self.add(formula)
        
        # Objects with different velocities
        v0 = 4
        mass = 2
        
        # Track KE values
        kevals = [0.5 * mass * v**2 for v in [2, 4, 6, 8]]
        
        # Show progression
        for i, ke in enumerate(kevals):
            circle = Circle(radius=0.3, color=BLUE, fill_opacity=0.7)
            circle.move_to(LEFT * 4 + RIGHT * i * 2.5)
            
            ke_label = Text(f"v={i*2+2}m/s", font_size=18, color=BLUE)
            ke_value = Text(f"KE={ke:.0f}J", font_size=20, color=YELLOW)
            
            ke_label.next_to(circle, UP)
            ke_value.next_to(circle, DOWN)
            
            self.add(circle, ke_label, ke_value)
        
        # Comparison
        comparison = Tex("KE \\propto v^2 \\Rightarrow \\text{doubling v quadruples KE}", font_size=28, color=GREEN)
        comparison.to_edge(DOWN)
        
        self.play(Write(comparison))
        
        self.wait(2)


class PotentialEnergyVisualization(Scene):
    """Visualize gravitational potential energy."""
    
    def construct(self):
        title = Text("Gravitational Potential Energy", font_size=40)
        title.to_edge(UP)
        self.add(title)
        
        formula = Tex("PE = mgh", font_size=48, color=ORANGE)
        formula.move_to(UP * 1.5)
        self.add(formula)
        
        # Height levels
        ground = Line(LEFT * 6, RIGHT * 6, color=GREEN)
        ground.shift(DOWN * 2)
        
        heights = [0, 1, 2, 3, 4]
        m = 2
        g = 9.8
        
        for h in heights:
            level = Line(LEFT * 4, RIGHT * 4, color=BLUE if h > 0 else GREEN)
            level.shift(UP * (h - 2))
            
            if h > 0:
                level_label = Text(f"h={h}m", font_size=18, color=BLUE)
            else:
                level_label = Text("Ground", font_size=18, color=GREEN)
            
            level_label.next_to(level, LEFT)
            
            pe = m * g * h
            pe_label = Text(f"PE={pe:.1f}J", font_size=18, color=YELLOW)
            pe_label.next_to(level, RIGHT)
            
            self.add(level, level_label, pe_label)
        
        self.add(ground)
        
        # Ball at different heights
        ball = Circle(radius=0.15, color=RED, fill_opacity=1)
        
        for h in [0, 2, 4]:
            ball.move_to(UP * (h - 2))
            self.add(ball)
            self.wait(0.5)
        
        self.wait(2)


class WorkEnergyTheorem(Scene):
    """Demonstrate work-energy theorem."""
    
    def construct(self):
        title = Text("Work-Energy Theorem", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Theorem
        theorem = Tex("W_{net} = \\Delta KE = KE_f - KE_i", font_size=36, color=ORANGE)
        theorem.to_edge(UP).shift(DOWN * 0.8)
        self.add(theorem)
        
        # Example: lifting
        block = Square(side_length=0.8, color=BLUE, fill_opacity=0.5)
        block.move_to(LEFT * 3)
        
        height = 3
        mass = 2
        g = 9.8
        
        # Starting position
        start_pos = block.get_center()
        
        self.add(block)
        
        # Arrow showing force
        force_arrow = Arrow(block.get_top(), block.get_top() + UP * 1.5, buff=0, color=RED)
        force_label = Text("F = mg", font_size=20, color=RED).next_to(force_arrow, RIGHT)
        
        displacement_arrow = Arrow(block.get_bottom(), block.get_bottom() + DOWN * 1.5, buff=0, color=GREEN)
        disp_label = Text("d = h", font_size=20, color=GREEN).next_to(displacement_arrow, RIGHT)
        
        self.add(force_arrow, force_label, displacement_arrow, disp_label)
        
        # Calculate work
        work = mass * g * height
        energy_change = Tex(f"W = F \\cdot d = {mass}g \\times {height} = {work:.1f}J", font_size=28, color=YELLOW)
        energy_change.to_edge(DOWN)
        
        self.play(Write(energy_change))
        
        self.wait(2)


class EnergyConservation(Scene):
    """Show conservation of mechanical energy."""
    
    def construct(self):
        title = Text("Conservation of Mechanical Energy", font_size=36)
        title.to_edge(UP)
        self.add(title)
        
        # Formula
        formula = Tex("KE_1 + PE_1 = KE_2 + PE_2", font_size=36, color=ORANGE)
        formula.to_edge(UP).shift(DOWN * 0.8)
        self.add(formula)
        
        # Pendulum setup
        pivot = Dot(color=BLACK)
        pivot.move_to(UP * 3)
        
        string = Line(pivot.get_center(), DOWN * 1.5, color=GREY)
        
        bob = Circle(radius=0.2, color=BLUE, fill_opacity=1)
        bob.move_to(string.get_end())
        
        self.add(pivot, string, bob)
        
        # Show at different positions
        angles = [PI/3, PI/6, 0, -PI/6, -PI/3]
        
        for angle in angles:
            x = 3 * np.sin(angle)
            y = 3 * np.cos(angle)
            bob.move_to(pivot.get_center() + np.array([x, -y, 0]))
            string.become(Line(pivot.get_center(), bob.get_center(), color=GREY))
            
            # Calculate energies
            h = y  # height above lowest point
            v_squared = 2 * 9.8 * (3 - h)  # v^2 = 2gh
            ke = 0.5 * 1 * v_squared  # mass = 1
            pe = 9.8 * h
            
            ke_label = Text(f"KE={ke:.1f}", font_size=16, color=GREEN)
            pe_label = Text(f"PE={pe:.1f}", font_size=16, color=RED)
            
            ke_label.next_to(bob, RIGHT)
            pe_label.next_to(bob, LEFT)
            
            if angle > angles[0]:
                self.remove(prev_ke, prev_pe)
            
            self.add(ke_label, pe_label)
            prev_ke, prev_pe = ke_label, pe_label
            
            self.wait(0.5)
        
        # Total energy line
        total_line = Line(LEFT * 3, RIGHT * 3, color=YELLOW, stroke_opacity=0.5)
        total_line.move_to(UP * 3)
        total_label = Text("Total Energy = Constant", font_size=24, color=YELLOW)
        total_label.next_to(total_line, UP)
        
        self.play(Create(total_line), Write(total_label))
        
        self.wait(2)


class SpringPotentialEnergy(Scene):
    """Visualize spring potential energy."""
    
    def construct(self):
        title = Text("Spring Potential Energy", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        formula = Tex("PE_s = \\frac{1}{2}kx^2", font_size=48, color=ORANGE)
        formula.move_to(UP * 1.5)
        self.add(formula)
        
        # Spring
        spring_walls = [
            Line(LEFT * 5 + UP * 0.5, LEFT * 5 + DOWN * 0.5, color=GREY),
            Line(RIGHT * 2 + UP * 0.5, RIGHT * 2 + DOWN * 0.5, color=GREY),
        ]
        
        # Compressed spring
        spring = Spring(
            width=3,
            height=0.3,
            number_of_coils=10,
            color=BLUE
        )
        spring.move_to(LEFT * 2)
        
        block = Square(side_length=0.6, color=RED, fill_opacity=0.5)
        block.move_to(spring.get_left() + LEFT * 0.3)
        
        self.add(*spring_walls, spring, block)
        
        # Compression labels
        x_values = [0, 0.5, 1, 1.5, 2]
        k = 10
        
        for x in x_values:
            pe = 0.5 * k * x**2
            x_label = Text(f"x={x:.1f}m", font_size=18, color=BLUE)
            pe_label = Text(f"PE={pe:.1f}J", font_size=18, color=YELLOW)
            
            x_label.to_edge(DOWN).shift(LEFT * 3 + UP * (x * 2 + 2))
            pe_label.next_to(x_label, RIGHT)
            
            self.add(x_label, pe_label)
        
        self.wait(2)


class PowerAndEnergy(Scene):
    """Explain power as energy transfer rate."""
    
    def construct(self):
        title = Text("Power", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Definition
        formula = Tex("P = \\frac{W}{t} = Fv", font_size=48, color=ORANGE)
        formula.move_to(UP * 1.5)
        self.add(formula)
        
        # Comparison scenarios
        scenarios = [
            ("Slow lift", "F=1000N, v=1m/s", "P=1000W", BLUE),
            ("Fast lift", "F=1000N, v=5m/s", "P=5000W", GREEN),
            ("Push slowly", "F=100N, v=1m/s", "P=100W", RED),
        ]
        
        for i, (name, force, power, color) in enumerate(scenarios):
            box = RoundedRectangle(
                Group(
                    Text(name, font_size=22, color=color),
                    Tex(force, font_size=20),
                    Tex(power, font_size=24, color=YELLOW)
                ).arrange(DOWN, buff=0.2),
                width=3, height=2,
                corner_radius=0.15,
                color=color
            )
            box.move_to(LEFT * 4 + RIGHT * i * 3 + UP * 0.5)
            
            self.add(box)
        
        # Unit
        unit = Tex("1 Watt = 1 Joule/second", font_size=28, color=GREEN)
        unit.to_edge(DOWN)
        
        self.play(Write(unit))
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - KineticEnergyVisualization")
    print("  - PotentialEnergyVisualization")
    print("  - WorkEnergyTheorem")
    print("  - EnergyConservation")
    print("  - SpringPotentialEnergy")
    print("  - PowerAndEnergy")
