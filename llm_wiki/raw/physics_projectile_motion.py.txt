"""
Manim Template: Physics - Projectile Motion
===========================================
Educational animations demonstrating projectile motion physics.
Includes: Parabolic trajectory, velocity components, range equation.

Usage:
    manim -ql physics_projectile_motion.py SceneName
    manim -qm physics_projectile_motion.py SceneName
"""

from manim import *
import numpy as np


class ProjectileTrajectory(Scene):
    """Visualize projectile motion with parabolic path."""
    
    def construct(self):
        title = Text("Projectile Motion", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Ground
        ground = Line(LEFT * 6, RIGHT * 6, color=GREEN)
        ground.shift(DOWN * 2)
        ground_label = Text("Ground", font_size=18, color=GREEN)
        ground_label.next_to(ground, LEFT)
        
        # Axes
        ax = Axes(
            x_range=[0, 12, 2],
            y_range=[0, 6, 1],
            x_length=10,
            y_length=5,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 2)
        
        # Projectile parameters
        v0 = 8  # initial velocity
        angle = 60 * DEGREES  # launch angle
        g = 9.8
        
        # Parabolic trajectory
        def trajectory(t):
            x = v0 * np.cos(angle) * t
            y = v0 * np.sin(angle) * t - 0.5 * g * t**2
            return np.array([x, y, 0])
        
        curve = ax.plot_parametric_curve(trajectory, t_range=[0, 2*v0*np.sin(angle)/g], color=BLUE)
        
        # Projectile (ball)
        ball = Circle(radius=0.15, color=RED, fill_opacity=1)
        
        # Initial velocity vector
        vel_vector = Arrow(
            ax.c2p(0, 0),
            ax.c2p(v0 * np.cos(angle) * 0.5, v0 * np.sin(angle) * 0.5),
            buff=0,
            color=YELLOW
        )
        vel_label = Text("v₀", font_size=20, color=YELLOW)
        vel_label.next_to(vel_vector, UP)
        
        self.add(ax, ground, curve, ball, vel_vector, vel_label)
        
        # Animate ball along path
        for t in np.linspace(0, 2*v0*np.sin(angle)/g, 50):
            pos = trajectory(t)
            ball.move_to(ax.c2p(pos[0], pos[1]))
            self.wait(0.03)
        
        # Time labels
        time_max = v0 * np.sin(angle) / g
        max_height = v0**2 * np.sin(angle)**2 / (2 * g)
        
        height_label = Text(f"Max height: {max_height:.1f}m", font_size=20, color=ORANGE)
        height_label.to_edge(RIGHT)
        
        self.play(Write(height_label))
        
        self.wait(2)


class VelocityComponents(Scene):
    """Show velocity components in projectile motion."""
    
    def construct(self):
        title = Text("Velocity Components", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        ground = Line(LEFT * 6, RIGHT * 6, color=GREEN)
        ground.shift(DOWN * 2)
        
        ax = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 6, 1],
            x_length=9,
            y_length=5,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 2)
        
        # Initial conditions
        v0 = 8
        theta = 60 * DEGREES
        
        # Component formulas
        vx_formula = Tex("v_x = v_0 \\cos\\theta", font_size=28, color=BLUE)
        vy_formula = Tex("v_y = v_0 \\sin\\theta - gt", font_size=28, color=RED)
        
        vx_formula.to_edge(LEFT).shift(RIGHT + UP * 2.5)
        vy_formula.to_edge(LEFT).shift(RIGHT + UP * 1.8)
        
        self.add(vx_formula, vy_formula)
        
        # Velocity vector that rotates
        ball = Circle(radius=0.12, color=ORANGE, fill_opacity=1)
        ball.move_to(ax.c2p(0, 0))
        
        v_total = Arrow(ORIGIN, ax.c2p(v0 * np.cos(theta), v0 * np.sin(theta)), buff=0, color=ORANGE)
        v_total.move_to(ball.get_center())
        
        self.add(ax, ground, ball, v_total)
        
        # Show at different times
        g = 9.8
        t_values = [0, 0.3, 0.6, 0.9, 1.2]
        
        for t in t_values:
            x = v0 * np.cos(theta) * t
            y = max(0, v0 * np.sin(theta) * t - 0.5 * g * t**2)
            
            if y <= 0:
                break
            
            # Update ball position
            ball.move_to(ax.c2p(x, y))
            
            # Current velocity components
            vx = v0 * np.cos(theta)
            vy = v0 * np.sin(theta) - g * t
            
            # Vx arrow
            vx_arrow = Arrow(
                ball.get_center(),
                ball.get_center() + RIGHT * vx * 0.15,
                buff=0,
                color=BLUE
            )
            
            # Vy arrow
            vy_arrow = Arrow(
                ball.get_center(),
                ball.get_center() + UP * vy * 0.15,
                buff=0,
                color=RED
            )
            
            # Labels
            vx_label = Text(f"vₓ={vx:.1f}", font_size=14, color=BLUE)
            vx_label.next_to(vx_arrow, UP)
            
            vy_label = Text(f"vᵧ={vy:.1f}", font_size=14, color=RED)
            vy_label.next_to(vy_arrow, RIGHT)
            
            if t > 0:
                self.remove(vx_arrow, vy_arrow, vx_label, vy_label)
            
            self.add(vx_arrow, vy_arrow, vx_label, vy_label)
            
            self.wait(0.5)
        
        self.wait(2)


class RangeEquation(Scene):
    """Derive and visualize the range equation."""
    
    def construct(self):
        title = Text("Range Equation", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Derivation
        steps = [
            Tex("R = v_0 \\cos\\theta \\cdot t_{flight}", font_size=28),
            Tex("t_{flight} = \\frac{2v_0 \\sin\\theta}{g}", font_size=28),
            Tex("R = \\frac{2v_0^2 \\sin\\theta \\cos\\theta}{g}", font_size=28),
            Tex("R = \\frac{v_0^2 \\sin(2\\theta)}{g}", font_size=32, color=YELLOW),
        ]
        
        for i, step in enumerate(steps):
            step.to_edge(UP).shift(DOWN * (1 + i * 0.8))
            self.add(step)
            if i > 0:
                self.play(FadeIn(step), run_time=0.5)
        
        # Show range vs angle
        ax = Axes(
            x_range=[0, 90, 15],
            y_range=[0, 12, 2],
            x_length=6,
            y_length=4,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 1.5 + RIGHT * 2)
        ax.add_labels({0: "0°", 45: "45°", 90: "90°"})
        
        # Range function (normalized)
        v0 = 10
        g = 10
        def R(theta_deg):
            theta = theta_deg * DEGREES
            return v0**2 * np.sin(2*theta) / g
        
        range_curve = ax.plot(R, x_range=[0, 90], color=BLUE)
        
        self.add(ax, range_curve)
        
        # Highlight 45 degrees
        max_point = Dot(ax.c2p(45, R(45)), color=RED)
        max_label = Text("Max at 45°", font_size=18, color=RED)
        max_label.next_to(max_point, UP)
        
        self.play(Create(max_point), Write(max_label))
        
        self.wait(2)


class TrajectoryWithAirResistance(Scene):
    """Compare trajectories with and without air resistance."""
    
    def construct(self):
        title = Text("Effect of Air Resistance", font_size=40)
        title.to_edge(UP)
        self.add(title)
        
        ground = Line(LEFT * 8, RIGHT * 8, color=GREEN)
        ground.shift(DOWN * 2)
        
        ax = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 5, 1],
            x_length=8,
            y_length=4,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 2)
        
        self.add(ax, ground)
        
        v0 = 8
        theta = 60 * DEGREES
        g = 9.8
        
        # Without air resistance (blue)
        def trajectory_no_air(t):
            x = v0 * np.cos(theta) * t
            y = v0 * np.sin(theta) * t - 0.5 * g * t**2
            return np.array([x, y, 0])
        
        curve_no_air = ax.plot_parametric_curve(
            trajectory_no_air, 
            t_range=[0, 2*v0*np.sin(theta)/g],
            color=BLUE
        )
        curve_no_air_label = Text("No air resistance", font_size=18, color=BLUE)
        curve_no_air_label.next_to(curve_no_air, UP)
        
        # With air resistance approximation (red)
        def trajectory_with_air(t):
            k = 0.1  # drag coefficient
            tau = v0 / (k * g)
            x = (v0 * np.cos(theta) / k) * (1 - np.exp(-k * t))
            y = (v0 * np.sin(theta) + g/k) / k * (1 - np.exp(-k * t)) - (g/k) * t
            return np.array([max(0, x), max(0, y), 0])
        
        curve_with_air = ax.plot_parametric_curve(
            trajectory_with_air,
            t_range=[0, 3],
            color=RED
        )
        curve_with_air_label = Text("With air resistance", font_size=18, color=RED)
        curve_with_air_label.next_to(curve_with_air, DOWN)
        
        self.add(curve_no_air, curve_with_air)
        self.add(curve_no_air_label, curve_with_air_label)
        
        # Legend
        legend = Group(
            Line(color=BLUE), curve_no_air_label,
            Line(color=RED), curve_with_air_label
        ).arrange(RIGHT, buff=0.3)
        legend.to_edge(DOWN)
        
        self.add(legend)
        
        self.wait(2)


class MonkeyAndHunter(Scene):
    """Classic monkey and hunter problem."""
    
    def construct(self):
        title = Text("Monkey & Hunter Problem", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Setup scene
        ground = Line(LEFT * 6, RIGHT * 6, color=GREEN)
        ground.shift(DOWN * 2.5)
        
        # Monkey at height
        monkey = Circle(radius=0.2, color=BROWN, fill_opacity=1)
        monkey.move_to(LEFT * 3 + UP * 2)
        monkey_label = Text("Monkey", font_size=16)
        monkey_label.next_to(monkey, LEFT)
        
        # Hunter at origin
        hunter = Circle(radius=0.15, color=BLUE, fill_opacity=1)
        hunter.move_to(ORIGIN + DOWN * 2.5)
        hunter_label = Text("Hunter", font_size=16)
        hunter_label.next_to(hunter, LEFT)
        
        # Aim direction
        aim_target = LEFT * 3 + UP * 2
        aim_arrow = Arrow(hunter.get_center(), aim_target, buff=0.3, color=YELLOW)
        
        self.add(ground, monkey, monkey_label, hunter, hunter_label, aim_arrow)
        
        # Explanation
        explanation = Tex(
            "\\text{Hunter should aim DIRECTLY at the monkey}",
            font_size=28,
            color=ORANGE
        )
        explanation.to_edge(DOWN)
        
        self.play(Write(explanation))
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - ProjectileTrajectory")
    print("  - VelocityComponents")
    print("  - RangeEquation")
    print("  - TrajectoryWithAirResistance")
    print("  - MonkeyAndHunter")
