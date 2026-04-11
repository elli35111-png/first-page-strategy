#!/usr/bin/env python3
"""
Outro Animation for First Page Strategy
Manim script for end screen with subscribe CTA.
Run with: manim -pql outro_animation.py OutroAnimation
"""

from manim import *

class OutroAnimation(Scene):
    """End screen animation with subscribe CTA."""

    def construct(self):
        # Dark background
        self.camera.background_color = "#0F0F1A"

        # Channel name
        channel_name = Text("FIRST PAGE STRATEGY", font_size=42, font="Montserrat")
        channel_name.set_color("#FFFFFF")

        # Subscribe prompt
        subscribe_text = Text("Subscribe for More", font_size=28, font="Open Sans")
        subscribe_text.set_color("#FF6B35")

        # YouTube subscribe icon representation
        play_button = Circle(radius=0.5, stroke_width=3)
        play_button.set_stroke("#FF6B35")

        play_icon = Triangle()
        play_icon.set_fill("#FF6B35")
        play_icon.scale(0.3)

        # Layout elements
        logo_text = Text("FPS", font_size=80, font="Montserrat")
        logo_text.set_color("#FF6B35")

        # Position elements
        logo_text.move_to(UP * 1.5)
        channel_name.next_to(logo_text, DOWN, buff=0.8)
        subscribe_text.next_to(channel_name, DOWN, buff=1.0)

        play_button.next_to(subscribe_text, RIGHT, buff=0.5)
        play_icon.next_to(play_button, RIGHT, buff=0.1)

        subscribe_button = VGroup(play_button, play_icon, subscribe_text)
        subscribe_button.move_to(DOWN * 1.5)

        # Animation sequence
        # Fade in logo
        self.play(
            FadeIn(logo_text, shift UP),
            run_time=0.8
        )

        # Channel name
        self.play(
            FadeIn(channel_name, shift DOWN),
            run_time=0.6
        )

        # Subscribe CTA
        self.play(
            FadeIn(subscribe_text, shift DOWN),
            run_time=0.5
        )

        # Play button
        self.play(
            GrowFromCenter(play_button),
            run_time=0.4
        )

        # Play icon
        self.play(
            FadeIn(play_icon),
            run_time=0.3
        )

        # Add accent line
        accent_line = Line(
            start=LEFT * 3,
            end=RIGHT * 3,
            stroke_width=2
        )
        accent_line.set_color("#16A085")
        accent_line.move_to(UP * 0.8)

        self.play(
            ShowCreation(accent_line),
            run_time=0.4
        )

        # Hold for viewing
        self.wait(3.0)

        # Fade out everything
        self.play(
            FadeOut(VGroup(
                logo_text, channel_name, subscribe_text,
                play_button, play_icon, accent_line
            )),
            run_time=1.0
        )


class MinimalOutro(Scene):
    """Simplified outro for shorter videos."""

    def construct(self):
        self.camera.background_color = "#0F0F1A"

        sub_text = Text("Subscribe", font_size=50, font="Montserrat")
        sub_text.set_color("#FF6B35")

        self.play(
            FadeIn(sub_text, scale_factor=0.9),
            run_time=0.5
        )
        self.wait(2.0)
        self.play(
            FadeOut(sub_text),
            run_time=0.5
        )


if __name__ == "__main__":
    import subprocess
    result = subprocess.run(
        ["manim", "--version"],
        capture_output=True,
        text=True
    )
    print(f"Manim installed: {result.returncode == 0}")

    print("""
Outro Animation Module Loaded.
Run with: manim -pql outro_animation.py OutroAnimation
Available scenes:
  - OutroAnimation: Full end screen with logo and subscribe CTA
  - MinimalOutro: Simple subscribe text
""")
