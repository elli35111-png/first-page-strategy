#!/usr/bin/env python3
"""
Intro Animation for First Page Strategy
Manim script for animated logo reveal.
Run with: manim -pql intro_animation.py IntroAnimation
"""

from manim import *

class IntroAnimation(Scene):
    """Animated logo reveal for channel intro."""

    def construct(self):
        # Background
        self.camera.background_color = "#0F0F1A"

        # Text elements
        brand_name = Text("FIRST PAGE STRATEGY", font_size=48, font="Montserrat")
        tagline = Text("Decode the Algorithm. Dominate the Search.", font_size=20, font="Open Sans")
        abbreviation = Text("FPS", font_size=120, font="Montserrat", stroke_width=2)

        # Create logo group
        logo_group = VGroup(abbreviation, brand_name, tagline)
        logo_group.arrange(DOWN, buff=0.5)

        # Animation sequence
        self.play(
            FadeIn(abbreviation, scale_factor=0.5, run_time=1.5)
        )

        # Color reveal
        self.play(
            abbreviation.animate.set_color("#FF6B35"),
            run_time=0.8
        )

        # Brand name fade in
        self.play(
            FadeIn(brand_name, shift DOWN),
            run_time=1.2
        )

        # Tagline reveal with slight delay
        self.wait(0.3)
        self.play(
            FadeIn(tagline, shift DOWN),
            run_time=1.0
        )

        # Hold for a moment
        self.wait(1.5)

        # Fade out
        self.play(
            FadeOut(logo_group),
            run_time=0.8
        )

        # Optional: Add geometric accents
        accent = Line(
            start=LEFT * 3,
            end=RIGHT * 3,
            stroke_width=3,
            stroke_opacity=0
        )
        accent.set_color("#16A085")

        self.play(
            ShowCreation(accent),
            accent.animate.set_stroke(opacity=1),
            run_time=0.5
        )
        self.wait(0.5)


class ShortIntro(Scene):
    """Shorter version for quick cuts."""

    def construct(self):
        self.camera.background_color = "#0F0F1A"

        fps = Text("FPS", font_size=100, font="Montserrat")
        fps.set_color("#FF6B35")

        self.play(
            FadeIn(fps, scale_factor=0.8),
            run_time=0.6
        )
        self.wait(0.8)
        self.play(
            FadeOut(fps),
            run_time=0.4
        )


if __name__ == "__main__":
    # Quick test render
    import subprocess
    result = subprocess.run(
        ["manim", "--version"],
        capture_output=True,
        text=True
    )
    print(f"Manim installed: {result.returncode == 0}")

    print("""
Intro Animation Module Loaded.
Run with: manim -pql intro_animation.py IntroAnimation
Available scenes:
  - IntroAnimation: Full 6-second intro with logo and tagline
  - ShortIntro: Quick 1.5-second logo reveal
""")
