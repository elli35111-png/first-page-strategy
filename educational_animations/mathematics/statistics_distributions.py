"""
Manim Template: Statistics - Distributions
==========================================
Educational animations for probability distributions.
Includes: Normal, Binomial, Poisson distributions.

Usage:
    manim -ql statistics_distributions.py SceneName
    manim -qm statistics_distributions.py SceneName
"""

from manim import *
import numpy as np


class NormalDistribution(Scene):
    """Visualize the normal distribution curve."""
    
    def construct(self):
        title = Text("Normal Distribution", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        ax = Axes(
            x_range=[-4, 4, 1],
            y_range=[0, 0.5, 0.1],
            x_length=10,
            y_length=5,
            axis_config={"include_tip": False},
        )
        ax.move_to(DOWN * 0.5)
        
        # Normal distribution PDF
        def normal_pdf(x, mu=0, sigma=1):
            return (1 / (sigma * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x - mu) / sigma) ** 2)
        
        curve = ax.plot(normal_pdf, x_range=[-4, 4], color=BLUE)
        curve_label = ax.get_graph_label(curve, label="f(x)")
        
        # Standard deviation regions
        regions_color = [BLUE, GREEN, ORANGE, RED]
        std_ranges = [1, 2, 3, 4]
        
        for std in std_ranges:
            area = ax.get_area(curve, x_range=[-std, std], color=regions_color[std-1], fill_opacity=0.2)
            area_label = Text(f"{std}σ: {round((1 - 2*(1 - np.exp(-0.5*std**2)/(std*np.sqrt(2*np.pi))))*100)}%", 
                            font_size=16, color=regions_color[std-1])
            area_label.next_to(ax, UP + LEFT, buff=0.3).shift(RIGHT * (std-1) * 1.5 + DOWN * 0.5)
            self.add(area, area_label)
        
        self.add(ax, curve, curve_label)
        
        # Formula
        formula = Tex(
            "f(x) = \\frac{1}{\\sigma\\sqrt{2\\pi}} e^{-\\frac{(x-\\mu)^2}{2\\sigma^2}}",
            font_size=28,
            color=YELLOW
        )
        formula.to_edge(DOWN)
        
        self.play(Write(formula))
        
        self.wait(2)


class BinomialDistribution(Scene):
    """Visualize binomial distribution."""
    
    def construct(self):
        title = Text("Binomial Distribution", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Formula
        formula = Tex("P(X=k) = \\binom{n}{k} p^k (1-p)^{n-k}", font_size=32)
        formula.to_edge(UP).shift(DOWN * 0.8)
        self.add(formula)
        
        # Parameters
        params = Text("n=10, p=0.5", font_size=24, color=ORANGE)
        params.next_to(formula, DOWN)
        self.add(params)
        
        # Histogram-style bars
        n = 10
        p = 0.5
        
        ax = Axes(
            x_range=[0, 11, 1],
            y_range=[0, 0.35, 0.05],
            x_length=8,
            y_length=4,
            axis_config={"include_tip": False},
        )
        ax.move_to(DOWN * 1)
        
        bars = []
        for k in range(n + 1):
            prob = np.math.comb(n, k) * (p ** k) * ((1 - p) ** (n - k))
            height = prob
            
            bar = Rectangle(
                width=0.5,
                height=height * ax.get_y_unit_size() * 8,
                fill_opacity=0.5,
                color=BLUE
            )
            bar.move_to(ax.c2p(k, height / 2))
            bars.append(bar)
        
        bars_group = Group(*bars)
        
        self.add(ax, bars_group)
        
        # Labels
        for k in [0, 5, 10]:
            label = Text(f"k={k}", font_size=16)
            label.move_to(ax.c2p(k, -0.03))
            self.add(label)
        
        self.wait(2)


class PoissonDistribution(Scene):
    """Visualize Poisson distribution."""
    
    def construct(self):
        title = Text("Poisson Distribution", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        formula = Tex("P(X=k) = \\frac{\\lambda^k e^{-\\lambda}}{k!}", font_size=36)
        formula.to_edge(UP).shift(DOWN * 0.8)
        self.add(formula)
        
        # Different lambda values
        lambdas = [2, 5, 8]
        colors = [BLUE, GREEN, ORANGE]
        
        ax = Axes(
            x_range=[0, 20, 2],
            y_range=[0, 0.35, 0.05],
            x_length=9,
            y_length=4,
            axis_config={"include_tip": False},
        )
        ax.move_to(DOWN * 0.8)
        
        self.add(ax)
        
        for lam, color in zip(lambdas, colors):
            points = []
            for k in range(21):
                prob = (lam ** k * np.exp(-lam)) / np.math.factorial(k)
                points.append(ax.c2p(k, prob))
            
            dots = [Dot(p, color=color, radius=0.05) for p in points]
            for dot in dots:
                self.add(dot)
                self.wait(0.02)
        
        # Legend
        legend = Group()
        for lam, color in zip(lambdas, colors):
            legend.add(
                Dot(color=color, radius=0.08),
                Text(f"λ={lam}", font_size=18, color=color)
            )
        legend.arrange(RIGHT, buff=0.3)
        legend.to_edge(DOWN)
        
        self.add(legend)
        
        self.wait(2)


class CentralLimitTheorem(Scene):
    """Demonstrate the Central Limit Theorem."""
    
    def construct(self):
        title = Text("Central Limit Theorem", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Show original uniform distribution
        original_label = Text("Original: Uniform Distribution", font_size=24)
        original_label.to_edge(LEFT).shift(LEFT * 1 + UP * 2)
        self.add(original_label)
        
        ax1 = Axes(
            x_range=[0, 10, 1],
            y_range=[0, 0.2, 0.05],
            x_length=4,
            y_length=2.5,
            axis_config={"include_tip": False},
        )
        ax1.move_to(LEFT * 3 + DOWN * 0.5)
        
        # Uniform bars
        for i in range(10):
            bar = Rectangle(width=0.35, height=0.1, fill_opacity=0.5, color=BLUE)
            bar.move_to(ax1.c2p(i + 0.5, 0.05))
            self.add(bar)
        
        self.add(ax1)
        
        # Show averaging process
        process_label = Text("Averaging n samples...", font_size=22, color=ORANGE)
        process_label.move_to(ORIGIN)
        self.add(process_label)
        
        # Mean arrows converging
        arrows = VGroup(*[Arrow(UP * 2, ORIGIN, buff=0.1, color=BLUE) for _ in range(5)])
        arrows.arrange(RIGHT, buff=0.5)
        
        self.play(Create(arrows), run_time=1)
        self.wait(0.5)
        self.play(FadeOut(arrows), FadeOut(process_label))
        
        # Final normal distribution
        ax2 = Axes(
            x_range=[-4, 4, 1],
            y_range=[0, 0.5, 0.1],
            x_length=4,
            y_length=2.5,
            axis_config={"include_tip": False},
        )
        ax2.move_to(RIGHT * 3 + DOWN * 0.5)
        
        normal_label = ax2.get_graph_label(
            ax2.plot(lambda x: np.exp(-x**2/2)/np.sqrt(2*np.pi), x_range=[-4, 4], color=RED),
            label="Normal Distribution"
        )
        
        self.add(ax2, normal_label)
        
        # Conclusion
        conclusion = Tex(
            "\\bar{X} \\to N(\\mu, \\frac{\\sigma^2}{n})",
            font_size=32,
            color=GREEN
        )
        conclusion.to_edge(DOWN)
        
        self.play(Write(conclusion))
        
        self.wait(2)


class ZScoreVisualization(Scene):
    """Explain z-scores and standardization."""
    
    def construct(self):
        title = Text("Z-Scores & Standardization", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Original distribution
        ax = Axes(
            x_range=[60, 100, 5],
            y_range=[0, 0.15, 0.03],
            x_length=8,
            y_length=4,
            axis_config={"include_tip": False},
        )
        ax.move_to(DOWN * 0.5)
        
        # Test scores ~ normal with mean 75, std 10
        def test_dist(x):
            return np.exp(-(x-75)**2/(2*100))/(10*np.sqrt(2*np.pi))
        
        curve = ax.plot(test_dist, x_range=[60, 100], color=BLUE)
        ax.addmissible_space = [60, 100]
        
        self.add(ax, curve)
        
        # Original mean line
        mean_line = Line(
            ax.c2p(75, 0),
            ax.c2p(75, 0.12),
            color=RED
        )
        mean_label = Text("μ = 75", font_size=20, color=RED)
        mean_label.next_to(mean_line, UP)
        
        # Score of interest
        score_line = Line(
            ax.c2p(88, 0),
            ax.c2p(88, test_dist(88)),
            color=YELLOW
        )
        score_label = Text("X = 88", font_size=20, color=YELLOW)
        score_label.next_to(score_line, UP)
        
        self.add(mean_line, mean_label, score_line, score_label)
        
        # Z-score formula
        formula = Tex("Z = \\frac{X - \\mu}{\\sigma} = \\frac{88 - 75}{10} = 1.3", font_size=32)
        formula.to_edge(DOWN)
        
        self.play(Write(formula))
        
        self.wait(2)


class ConfidenceIntervals(Scene):
    """Visualize confidence intervals."""
    
    def construct(self):
        title = Text("Confidence Intervals", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        ax = Axes(
            x_range=[-4, 4, 1],
            y_range=[0, 0.5, 0.1],
            x_length=9,
            y_length=4,
            axis_config={"include_tip": False},
        )
        ax.move_to(DOWN * 0.5)
        
        # Normal curve
        curve = ax.plot(lambda x: np.exp(-x**2/2)/np.sqrt(2*np.pi), x_range=[-4, 4], color=BLUE)
        self.add(ax, curve)
        
        # Multiple samples
        means = [0.3, -0.2, 0.1, 0.5, -0.4, 0.0, 0.2, -0.1]
        
        for i, mean in enumerate(means):
            # CI interval
            lower = mean - 1.96/np.sqrt(50)
            upper = mean + 1.96/np.sqrt(50)
            
            ci_line = Line(
                ax.c2p(lower, 0.3 - i*0.08),
                ax.c2p(upper, 0.3 - i*0.08),
                color=GREEN if abs(mean) < 1.96/np.sqrt(50) else RED,
                stroke_width=3
            )
            
            mean_dot = Dot(ax.c2p(mean, 0.3 - i*0.08), color=BLUE, radius=0.04)
            
            self.add(ci_line, mean_dot)
        
        # True mean line
        true_line = Line(ax.c2p(0, 0.05), ax.c2p(0, 0.4), color=ORANGE, stroke_width=2)
        true_label = Text("True μ", font_size=20, color=ORANGE)
        true_label.next_to(true_line, LEFT)
        
        self.add(true_line, true_label)
        
        # Explanation
        explanation = Text("95% of intervals contain the true mean", font_size=28, color=YELLOW)
        explanation.to_edge(DOWN)
        
        self.play(Write(explanation))
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - NormalDistribution")
    print("  - BinomialDistribution")
    print("  - PoissonDistribution")
    print("  - CentralLimitTheorem")
    print("  - ZScoreVisualization")
    print("  - ConfidenceIntervals")
