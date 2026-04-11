#!/usr/bin/env python3
"""
Batch video generator for First Page Academy
Generates TTS audio + combines with Manim animations
"""
import urllib.request
import json
import os
import subprocess
from datetime import datetime

# Config
API_KEY = "sk_65e1fdcd9735e134e0b794a026547828eb9702d241568fa5"
VOICE_ID = "21m00Tcm4TlvDq8ikWAM"
OUTPUT_DIR = "/Users/ellicakar/first_page_strategy/tts_pipeline/test_output"
ANIMATIONS_DIR = "/Users/ellicakar/first_page_strategy/educational_animations/mathematics/media/videos/derivative_animation_no_latex/480p15"
FFPROBE = "/opt/homebrew/bin/ffmpeg"

SCRIPTS = {
    "product_rule": {
        "title": "The Product Rule — Multiply Functions Like a Pro",
        "anim": "DerivativeAsSlope.mp4",
        "script": """Welcome to First Page Academy. Today, we're mastering the product rule — how to differentiate functions that are multiplied together.

The product rule is essential when you have two functions multiplied and can't just use the chain rule or power rule.

Here's the formula: If y equals f of x times g of x, then dy dx equals f of x times g prime of x, plus g of x times f prime of x.

Let me show you with a real example. Find the derivative of y equals x squared times sine of x.

Step one: Identify your two functions. f of x equals x squared. g of x equals sine of x.

Step two: Find f prime of x. That's 2x. Find g prime of x. That's cosine of x.

Step three: Apply the formula. y prime equals x squared times cosine of x, plus sine of x times 2x.

We can simplify: that's x squared cosine of x plus 2x sine of x. And that's our answer.

Pro tip: Remember — it's not the product of the derivatives! Many students make this mistake. It's f times g prime plus g times f prime.

Practice with polynomial times trig functions, then tackle exponential times polynomial. That's where the product rule really shines.

Don't forget to like and subscribe for more calculus mastery. Until next time!"""
    },
    "quotient_rule": {
        "title": "The Quotient Rule — Divide Functions Correctly",
        "anim": "DerivativeAsSlope.mp4",
        "script": """Welcome to First Page Academy. Today, we're conquering the quotient rule — how to differentiate functions divided by each other.

The quotient rule is one of the most important differentiation techniques. Don't worry, we'll break it down step by step.

Here's the formula: If y equals f of x over g of x, then dy dx equals f prime of x times g of x, minus f of x times g prime of x, all over g of x squared.

Let me show you with a real example. Find the derivative of y equals x cubed over x plus one.

Step one: Identify your numerator and denominator. f of x equals x cubed. g of x equals x plus one.

Step two: Find f prime of x — that's 3x squared. Find g prime of x — that's just 1.

Step three: Apply the formula. y prime equals 3x squared times x plus one, minus x cubed times 1, all over x plus one squared.

Step four: Simplify. Expand the numerator: 3x cubed plus 3x squared, minus x cubed, equals 2x cubed plus 3x squared. So final answer: y prime equals 2x cubed plus 3x squared, over x plus one squared.

Pro tip: Always check if you can simplify first. Sometimes quotient rule isn't necessary if the function reduces.

Practice with polynomial over polynomial, then try trig functions over polynomials. That'll build your confidence.

Don't forget to like and subscribe for more calculus mastery. Until next time!"""
    },
    "trig_derivatives": {
        "title": "Derivatives of Trigonometric Functions — Sin, Cos, Tan",
        "anim": "DerivativeAsSlope.mp4",
        "script": """Welcome to First Page Academy. Today, we're deriving the derivatives of the three essential trigonometric functions: sine, cosine, and tangent.

Let's start with sine. The derivative of sine of x equals cosine of x. That's one of the most beautiful results in calculus.

Next, cosine. The derivative of cosine of x equals negative sine of x. Notice the negative sign.

Now tangent. The derivative of tangent of x equals secant squared of x. This one is less intuitive but we'll show why it works.

Let me show you how to apply these. Find the derivative of y equals 3 sine of x plus 2 cosine of x.

Step one: Differentiate each term separately. d of dx of 3 sine of x is 3 times cosine of x. d of dx of 2 cosine of x is negative 2 times sine of x.

So our answer: y prime equals 3 cosine of x minus 2 sine of x.

Let's do a chain rule example. Find the derivative of y equals sine of 5x.

Step one: Outer function is sine of u. Inner function is u equals 5x.

Step two: Derivative of sine of u is cosine of u. Derivative of 5x is 5.

Step three: Apply chain rule. y prime equals 5 times cosine of 5x.

Pro tip: Memorize these three derivatives. They come up constantly in physics and engineering problems involving waves, oscillations, and circular motion.

Practice with chain rule applications, then try the product rule with trig functions. You'll be a master in no time.

Don't forget to like and subscribe for more calculus mastery. Until next time!"""
    },
    "momentum": {
        "title": "Conservation of Momentum — Newton's Laws Part 4",
        "anim": "NewtonsFirstLaw.mp4",
        "script": """Welcome to First Page Academy. Today, we're exploring the conservation of momentum — one of the most fundamental principles in physics.

Momentum is the product of mass and velocity. It's a vector quantity, meaning it has both magnitude and direction.

The conservation of momentum states: in a closed system with no external forces, the total momentum before any interaction equals the total momentum after.

Let's look at a collision example. A 2 kilogram ball moving at 5 meters per second collides with a stationary 3 kilogram ball. What are their velocities after an elastic collision?

Step one: Write the momentum equation. Initial momentum equals final momentum.

Step two: Set up the equation. 2 times 5, plus 3 times 0, equals 2 times v1, plus 3 times v2.

So 10 equals 2v1 plus 3v2.

Step three: For elastic collisions, we also use conservation of kinetic energy. 0.5 times 2 times 5 squared equals 0.5 times 2 times v1 squared plus 0.5 times 3 times v2 squared.

Solving these two equations simultaneously: v1 equals 1 meters per second. v2 equals 2.67 meters per second.

Pro tip: In perfectly inelastic collisions where objects stick together, simply add the masses. The combined mass moves with the shared velocity.

This principle applies to rocket propulsion, car crashes, and even pool ball breaks. Master this and you'll understand half of mechanics.

Don't forget to like and subscribe for more physics mastery. Until next time!"""
    },
    "kinetic_energy": {
        "title": "Kinetic Energy — The Energy of Motion",
        "anim": "NewtonsSecondLawFma.mp4",
        "script": """Welcome to First Page Academy. Today, we're diving into kinetic energy — the energy an object possesses due to its motion.

Kinetic energy is defined as one half times mass times velocity squared. The units are Joules, which equal kilogram meters squared per second squared.

Let's work through an example. A 10 kilogram object moves at 4 meters per second. What is its kinetic energy?

Step one: Write the formula. Kinetic energy equals one half m v squared.

Step two: Plug in the values. KE equals 0.5 times 10 times 4 squared.

Step three: Calculate. 0.5 times 10 is 5. 4 squared is 16. So 5 times 16 equals 80 Joules.

Now let's talk about the work-energy theorem. The work done on an object equals its change in kinetic energy.

Example: A 2 kilogram block starts at rest and accelerates to 5 meters per second over a distance of 10 meters. What force was applied?

Step one: Find the final kinetic energy. KE equals 0.5 times 2 times 5 squared equals 25 Joules.

Step two: Work equals force times distance. So force equals work over distance equals 25 over 10 equals 2.5 Newtons.

Pro tip: Kinetic energy depends on the square of velocity. Double the speed and you quadruple the kinetic energy. This is why car safety is so critical at highway speeds.

This concept is foundational for understanding collisions, roller coasters, and athletic performance.

Don't forget to like and subscribe for more physics mastery. Until next time!"""
    },
    "wave_mechanics": {
        "title": "Wave Mechanics — Frequency, Wavelength, and Wave Speed",
        "anim": "NewtonsThirdLaw.mp4",
        "script": """Welcome to First Page Academy. Today, we're exploring wave mechanics — how waves propagate and what determines their speed.

Three fundamental properties define any wave: wavelength, frequency, and wave speed.

Wavelength, represented by lambda, is the distance between two consecutive peaks. Frequency, represented by f, is the number of cycles per second, measured in Hertz.

The wave speed equation: v equals lambda times f. This simple relationship governs all wave phenomena.

Let's do an example. A wave has wavelength 2 meters and frequency 50 Hertz. What is its speed?

Step one: Write the wave speed equation. v equals lambda f.

Step two: Plug in. v equals 2 meters times 50 Hertz.

Step three: Calculate. v equals 100 meters per second.

Now let's look at a more complex scenario. A sound wave travels at 340 meters per second in air. If its frequency is 440 Hertz, what is its wavelength?

Step one: Rearrange the wave speed equation. Lambda equals v over f.

Step two: Plug in. Lambda equals 340 over 440.

Step three: Calculate. Lambda equals 0.77 meters.

Pro tip: Electromagnetic waves always travel at the speed of light, 3 times 10 to the 8 meters per second. So for light waves, wavelength directly determines color — red has the longest, violet the shortest.

This is fundamental for understanding sound, light, radio waves, and all electromagnetic radiation.

Don't forget to like and subscribe for more physics mastery. Until next time!"""
    },
    "integration_basics": {
        "title": "Integration Basics — The Reverse of Differentiation",
        "anim": "DerivativeAsSlope.mp4",
        "script": """Welcome to First Page Academy. Today, we're introducing integration — the inverse operation of differentiation.

If differentiation gives us the derivative, integration gives us the antiderivative. It's like undoing differentiation.

The indefinite integral of f of x dx equals F of x plus C. The C is the constant of integration — essential because derivatives of constants are zero.

Let's start with a basic example. Find the integral of x squared dx.

Step one: Apply the power rule for integration. Increase the power by 1 and divide by the new power.

Step two: x to the power of 2 becomes x to the power of 3 over 3.

So the integral is x cubed over 3 plus C.

Let's try another. Find the integral of 5 times x to the 4 dx.

Step one: Bring the coefficient along. 5 times x to the 5 over 5.

Step two: Simplify. The 5s cancel, leaving x to the 5 plus C.

Now let's do a real application. Find the position function given velocity v of t equals 3t squared plus 2, with initial position s of 0 equals 5.

Step one: Integrate velocity to get position. s of t equals integral of 3t squared plus 2 dt.

Step two: Integrate term by term. 3 times t cubed over 3 is t cubed. 2t plus C.

Step three: Use the initial condition. s of 0 equals 0 plus 0 plus C equals 5. So C equals 5.

Final answer: s of t equals t cubed plus 2t plus 5.

Pro tip: Always include the constant of integration. Forgetting C is the most common mistake in integration.

Practice with polynomial integrals, then tackle trig integrals. Integration is the gateway to calculating areas, volumes, and accumulated quantities.

Don't forget to like and subscribe for more calculus mastery. Until next time!"""
    },
    "chain_rule_applied": {
        "title": "Chain Rule Masterclass — 5 Examples in 10 Minutes",
        "anim": "DerivativeAsSlope.mp4",
        "script": """Welcome to First Page Academy. Today, we're doing a chain rule masterclass — five examples in ten minutes to solidify your understanding.

Remember: the chain rule differentiates composite functions. If y equals f of g of x, then dy dx equals f prime of g of x times g prime of x.

Example one: y equals sin of 3x. Outer is sine, inner is 3x. Answer: 3 cosine of 3x.

Example two: y equals x squared plus 1 to the power of 5. Outer is u to the 5, inner is x squared plus 1. Answer: 5 times x squared plus 1 to the 4 times 2x, which simplifies to 10x times x squared plus 1 to the 4.

Example three: y equals e to the 2x squared plus 1. Outer is e to the u, inner is 2x squared plus 1. Answer: e to the 2x squared plus 1 times 4x.

Example four: y equals square root of x squared plus 4. Remember, square root is x to the one half. Outer is u to the one half, inner is x squared plus 4. Answer: one half times x squared plus 4 to the negative one half times 2x, which simplifies to x over square root of x squared plus 4.

Example five: y equals ln of sine of x. Outer is ln of u, inner is sine of x. Answer: one over sine of x times cosine of x, which simplifies to cotangent of x.

Pro tip: Always identify your outer and inner functions first. Say them out loud: outer, inner, derivative of outer, derivative of inner, multiply.

Practice these until they're automatic. Chain rule is used in every field of calculus and physics.

Don't forget to like and subscribe for more calculus mastery. Until next time!"""
    }
}

def generate_tts(text, filename):
    """Generate TTS audio using ElevenLabs API"""
    data = json.dumps({
        "text": text,
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75,
            "style": 0.0,
            "use_speaker_boost": True
        }
    }).encode()
    
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}",
        data=data,
        headers={
            "xi-api-key": API_KEY,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg"
        }
    )
    
    print(f"  Generating audio: {filename}")
    r = urllib.request.urlopen(req, timeout=120)
    audio_data = r.read()
    
    output_path = os.path.join(OUTPUT_DIR, "audio")
    os.makedirs(output_path, exist_ok=True)
    
    filepath = os.path.join(output_path, filename)
    with open(filepath, "wb") as f:
        f.write(audio_data)
    
    print(f"  Saved: {len(audio_data)} bytes")
    return filepath

def combine_video_audio(video_path, audio_path, output_name):
    """Combine video with audio using ffmpeg"""
    output_path = os.path.join(OUTPUT_DIR, output_name)
    
    # Check if video exists
    if not os.path.exists(video_path):
        print(f"  Video not found: {video_path}")
        return None
    
    cmd = [
        FFPROBE, "-y",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "libx264", "-c:a", "aac",
        "-shortest",
        output_path
    ]
    
    print(f"  Combining video + audio: {output_name}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"  Success: {output_path}")
        return output_path
    else:
        print(f"  Error: {result.stderr[-500:]}")
        return None

def main():
    print("=" * 60)
    print("First Page Academy - Batch Video Generator")
    print(f"Started: {datetime.now()}")
    print("=" * 60)
    
    # Create output directories
    os.makedirs(os.path.join(OUTPUT_DIR, "audio"), exist_ok=True)
    
    # Find available animations
    base_animation = "/Users/ellicakar/first_page_strategy/educational_animations/mathematics/media/videos/derivative_animation_no_latex/480p15/DerivativeAsSlope.mp4"
    newton_animations = {
        "first": "/Users/ellicakar/first_page_strategy/tts_pipeline/test_output/videos/media/videos/newtons_first_law/480p15/NewtonsFirstLaw.mp4",
        "second": "/Users/ellicakar/first_page_strategy/tts_pipeline/test_output/videos/media/videos/newtons_second_law/480p15/NewtonsSecondLawFma.mp4",
        "third": "/Users/ellicakar/first_page_strategy/tts_pipeline/test_output/videos/media/videos/newtons_third_law/480p15/NewtonsThirdLaw.mp4",
    }
    
    for name, info in SCRIPTS.items():
        print(f"\n[{name}]")
        print(f"  Title: {info['title']}")
        
        # Generate TTS
        audio_path = generate_tts(info['script'], f"{name}_audio.mp3")
        
        # Pick animation
        if "momentum" in name or "kinetic" in name or "wave" in name:
            # Physics
            if "momentum" in name:
                anim = newton_animations["first"]
            elif "kinetic" in name:
                anim = newton_animations["second"]
            else:
                anim = newton_animations["third"]
        else:
            anim = base_animation
        
        # Combine
        output = combine_video_audio(anim, audio_path, f"{name}_final.mp4")
        
        if output:
            size = os.path.getsize(output) / 1024
            print(f"  Final video: {size:.0f} KB")
    
    print("\n" + "=" * 60)
    print(f"Completed: {datetime.now()}")
    print("=" * 60)

if __name__ == "__main__":
    main()