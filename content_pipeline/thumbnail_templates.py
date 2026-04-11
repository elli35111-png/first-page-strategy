"""
Thumbnail Templates for Educational YouTube Videos
Creates 1280x720 YouTube thumbnails with various styles using PIL
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
import os
from typing import Tuple, Optional, List
import textwrap


class ThumbnailTemplates:
    """Collection of thumbnail templates for educational content."""
    
    THUMBNAIL_SIZE = (1280, 720)
    
    # Color palettes for different subjects
    PALETTES = {
        'math': {
            'primary': '#4A90D9',
            'secondary': '#2C5F8A',
            'accent': '#F5A623',
            'text': '#FFFFFF',
            'background': '#1A2B4A'
        },
        'physics': {
            'primary': '#7B68EE',
            'secondary': '#483D8B',
            'accent': '#00CED1',
            'text': '#FFFFFF',
            'background': '#1C1C3C'
        },
        'engineering': {
            'primary': '#2E8B57',
            'secondary': '#1B4D3E',
            'accent': '#FFD700',
            'text': '#FFFFFF',
            'background': '#0D2818'
        },
        'chemistry': {
            'primary': '#FF6B6B',
            'secondary': '#8B0000',
            'accent': '#32CD32',
            'text': '#FFFFFF',
            'background': '#2D1B1B'
        },
        'biology': {
            'primary': '#20B2AA',
            'secondary': '#006666',
            'accent': '#98FB98',
            'text': '#FFFFFF',
            'background': '#0D3333'
        },
        'general': {
            'primary': '#FF5722',
            'secondary': '#BF360C',
            'accent': '#FFC107',
            'text': '#FFFFFF',
            'background': '#2D2D2D'
        },
        'history': {
            'primary': '#8B4513',
            'secondary': '#654321',
            'accent': '#DAA520',
            'text': '#FFFFFF',
            'background': '#1A1209'
        },
        'cs': {
            'primary': '#00FF00',
            'secondary': '#006400',
            'accent': '#00FFFF',
            'text': '#FFFFFF',
            'background': '#0A0A0A'
        }
    }
    
    def __init__(self, output_dir: str = "./thumbnails"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def _load_font(self, size: int) -> ImageFont.FreeTypeFont:
        """Load a font, using default if custom font not available."""
        try:
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
        except:
            return ImageFont.load_default()
    
    def create_gradient_background(self, width: int, height: int, 
                                   color1: str, color2: str, 
                                   direction: str = 'vertical') -> Image.Image:
        """Create a gradient background."""
        img = Image.new('RGB', (width, height))
        r1, g1, b1 = self._hex_to_rgb(color1)
        r2, g2, b2 = self._hex_to_rgb(color2)
        
        for y in range(height):
            if direction == 'vertical':
                ratio = y / height
            else:
                ratio = 0.5
            
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            
            for x in range(width):
                img.putpixel((x, y), (r, g, b))
        
        return img
    
    # ========== TEMPLATE 1: Math Equation Style ==========
    def template_math_equation(self, title: str, equation: str = None,
                                topic: str = "MATH", palette: str = 'math') -> Image.Image:
        """Math-themed thumbnail with equation elements."""
        colors = self.PALETTES.get(palette, self.PALETTES['math'])
        w, h = self.THUMBNAIL_SIZE
        
        # Create gradient background
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Add decorative math symbols
        font_large = self._load_font(120)
        math_symbols = ['sum', 'int', 'pi', 'infinity', 'partial', 'Delta', 'sqrt', 'theta']
        for i, symbol in enumerate(math_symbols):
            x = 50 + (i % 4) * 300
            y = 50 + (i // 4) * 300
            draw.text((x, y), symbol, fill=colors['primary'] + '40')
        
        # Add grid lines (graph paper effect)
        for x in range(0, w, 40):
            draw.line([(x, 0), (x, h)], fill=colors['primary'] + '20', width=1)
        for y in range(0, h, 40):
            draw.line([(0, y), (w, y)], fill=colors['primary'] + '20', width=1)
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (250, 110)], radius=15, fill=colors['accent'])
        draw.text((70, 65), topic, fill=colors['background'], font=self._load_font(36))
        
        # Main equation if provided
        if equation:
            draw.text((w//2, h//3), equation, fill=colors['text'], font=self._load_font(72), anchor='mm')
        
        # Title text with shadow
        draw.text((w//2, h-120), title, fill=colors['background'], font=self._load_font(58), anchor='mm')
        draw.text((w//2+3, h-123), title, fill=colors['text'], font=self._load_font(58), anchor='mm')
        
        # Decorative border
        draw.rectangle([(10, 10), (w-10, h-10)], outline=colors['accent'], width=4)
        
        return img
    
    # ========== TEMPLATE 2: Physics Diagram Style ==========
    def template_physics_diagram(self, title: str, topic: str = "PHYSICS",
                                  diagram_type: str = 'motion') -> Image.Image:
        """Physics-themed thumbnail with diagram elements."""
        colors = self.PALETTES['physics']
        w, h = self.THUMBNAIL_SIZE
        
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Draw physics diagram elements based on type
        if diagram_type == 'motion':
            # Motion arrows
            for i in range(5):
                start_x = 100 + i * 200
                draw.line([(start_x, h//2), (start_x + 150, h//2)], fill=colors['accent'], width=6)
                # Arrowhead
                draw.polygon([(start_x + 150, h//2), (start_x + 130, h//2 - 20), 
                             (start_x + 130, h//2 + 20)], fill=colors['accent'])
            
            # Velocity labels
            for i in range(5):
                draw.text((100 + i * 200, h//2 - 40), f"v{i+1}", fill=colors['text'], 
                         font=self._load_font(24), anchor='mm')
        
        elif diagram_type == 'circuit':
            # Simple circuit elements
            draw.line([(200, h//2), (300, h//2)], fill=colors['accent'], width=4)
            for x in range(300, 400, 20):
                draw.line([(x, h//2 - 15), (x + 10, h//2 + 15)], fill=colors['accent'], width=3)
            draw.line([(400, h//2), (500, h//2)], fill=colors['accent'], width=4)
            
            # Battery symbol
            draw.rectangle([(100, h//2 - 30), (140, h//2 + 30)], outline=colors['accent'], width=3)
            draw.text((120, h//2), "+", fill=colors['accent'], font=self._load_font(20), anchor='mm')
            draw.text((120, h//2 + 15), "-", fill=colors['accent'], font=self._load_font(16), anchor='mm')
        
        elif diagram_type == 'wave':
            # Wave pattern
            points = []
            for x in range(100, w - 100):
                y = h//2 + math.sin((x - 100) * 0.05) * 80
                points.append((x, y))
            for i in range(len(points) - 1):
                draw.line([points[i], points[i+1]], fill=colors['accent'], width=4)
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (280, 110)], radius=15, fill=colors['primary'])
        draw.text((70, 65), topic, fill=colors['text'], font=self._load_font(36))
        
        # Title
        draw.text((w//2, h-100), title, fill=colors['background'], font=self._load_font(54), anchor='mm')
        draw.text((w//2+3, h-103), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 3: Engineering Blueprint Style ==========
    def template_engineering_blueprint(self, title: str, topic: str = "ENGINEERING") -> Image.Image:
        """Engineering-themed thumbnail with blueprint aesthetics."""
        colors = self.PALETTES['engineering']
        w, h = self.THUMBNAIL_SIZE
        
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Blueprint grid
        for x in range(0, w, 60):
            draw.line([(x, 0), (x, h)], fill='#3CB37120', width=1)
        for y in range(0, h, 60):
            draw.line([(0, y), (w, y)], fill='#3CB37120', width=1)
        
        # Technical drawing elements - gear
        center_x, center_y = w - 250, 250
        outer_r, inner_r = 100, 60
        teeth = 12
        
        for i in range(teeth):
            angle = i * (360 / teeth)
            rad = math.radians(angle)
            
            x1 = center_x + int(outer_r * math.cos(rad))
            y1 = center_y + int(outer_r * math.sin(rad))
            x2 = center_x + int(inner_r * math.cos(rad))
            y2 = center_y + int(inner_r * math.sin(rad))
            
            draw.line([(x1, y1), (x2, y2)], fill=colors['accent'], width=8)
        
        draw.ellipse([(center_x - inner_r, center_y - inner_r),
                     (center_x + inner_r, center_y + inner_r)], 
                    outline=colors['accent'], width=4)
        draw.ellipse([(center_x - 25, center_y - 25),
                     (center_x + 25, center_y + 25)],
                    outline=colors['accent'], width=3)
        
        # Dimension lines
        draw.line([(100, h - 200), (500, h - 200)], fill=colors['accent'], width=2)
        draw.line([(100, h - 210), (100, h - 190)], fill=colors['accent'], width=2)
        draw.line([(500, h - 210), (500, h - 190)], fill=colors['accent'], width=2)
        draw.text((300, h - 230), "10.0m", fill=colors['accent'], font=self._load_font(24), anchor='mm')
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (320, 110)], radius=15, fill=colors['accent'])
        draw.text((70, 65), topic, fill=colors['background'], font=self._load_font(36))
        
        # Title
        draw.text((w//2, h-80), title, fill=colors['background'], font=self._load_font(54), anchor='mm')
        draw.text((w//2+3, h-83), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 4: General Icon Style ==========
    def template_general_icon(self, title: str, topic: str = "EDUCATION",
                               icon_char: str = "[BOOK]") -> Image.Image:
        """General education thumbnail with icon."""
        colors = self.PALETTES['general']
        w, h = self.THUMBNAIL_SIZE
        
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Large icon text in background (faded)
        draw.text((w//2, h//2 - 50), icon_char, fill=colors['primary'] + '30', 
                 font=self._load_font(200), anchor='mm')
        
        # Circular accent
        draw.ellipse([(w//2 - 200, h//2 - 200), (w//2 + 200, h//2 + 200)],
                    outline=colors['accent'], width=8)
        draw.ellipse([(w//2 - 180, h//2 - 180), (w//2 + 180, h//2 + 180)],
                    outline=colors['accent'] + '60', width=4)
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (280, 110)], radius=15, fill=colors['accent'])
        draw.text((70, 65), topic, fill=colors['background'], font=self._load_font(36))
        
        # Title
        draw.text((w//2, h-100), title, fill=colors['background'], font=self._load_font(54), anchor='mm')
        draw.text((w//2+3, h-103), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 5: Chemistry Molecule Style ==========
    def template_chemistry(self, title: str, topic: str = "CHEMISTRY") -> Image.Image:
        """Chemistry-themed thumbnail with molecule visualization."""
        colors = self.PALETTES['chemistry']
        w, h = self.THUMBNAIL_SIZE
        
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Simple molecule representation (water-like)
        atoms = [
            (w//2, h//2 - 80),  # O
            (w//2 - 100, h//2 + 80),  # H1
            (w//2 + 100, h//2 + 80),  # H2
        ]
        
        # Bonds
        draw.line([atoms[0], atoms[1]], fill=colors['accent'], width=8)
        draw.line([atoms[0], atoms[2]], fill=colors['accent'], width=8)
        
        # Atoms
        for i, (x, y) in enumerate(atoms):
            radius = 40 if i == 0 else 30
            color = '#FF6B6B' if i == 0 else '#FFFFFF'
            draw.ellipse([(x - radius, y - radius), (x + radius, y + radius)],
                        fill=color, outline=colors['text'], width=3)
        
        # Electron orbits (decorative)
        for i in range(3):
            orbit = i + 1
            draw.ellipse([(w//2 - 150*orbit, h//2 - 150*orbit),
                         (w//2 + 150*orbit, h//2 + 150*orbit)],
                        outline=colors['accent'] + '30', width=2)
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (300, 110)], radius=15, fill=colors['primary'])
        draw.text((70, 65), topic, fill=colors['text'], font=self._load_font(36))
        
        # Title
        draw.text((w//2, h-80), title, fill=colors['background'], font=self._load_font(54), anchor='mm')
        draw.text((w//2+3, h-83), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 6: Biology Cell Style ==========
    def template_biology(self, title: str, topic: str = "BIOLOGY") -> Image.Image:
        """Biology-themed thumbnail with cell visualization."""
        colors = self.PALETTES['biology']
        w, h = self.THUMBNAIL_SIZE
        
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Cell membrane (outer)
        draw.ellipse([(w//2 - 250, h//2 - 200), (w//2 + 250, h//2 + 200)],
                    outline=colors['accent'], width=6)
        
        # Nucleus
        draw.ellipse([(w//2 - 80, h//2 - 60), (w//2 + 80, h//2 + 60)],
                    fill=colors['primary'], outline=colors['accent'], width=4)
        
        # Organelles (mitochondria-like)
        for i in range(4):
            angle = i * 45
            ox = w//2 + int(150 * math.cos(math.radians(angle)))
            oy = h//2 + int(120 * math.sin(math.radians(angle)))
            draw.ellipse([(ox - 30, oy - 15), (ox + 30, oy + 15)],
                        outline=colors['accent'], width=3)
        
        # DNA helix suggestion
        dna_x = 150
        for y in range(100, h - 100, 20):
            offset = math.sin(y * 0.1) * 20
            draw.ellipse([(dna_x + offset - 5, y - 5), (dna_x + offset + 5, y + 5)],
                        fill=colors['accent'])
            draw.ellipse([(dna_x + 50 - offset - 5, y - 5), (dna_x + 50 - offset + 5, y + 5)],
                        fill=colors['primary'])
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (260, 110)], radius=15, fill=colors['primary'])
        draw.text((70, 65), topic, fill=colors['text'], font=self._load_font(36))
        
        # Title
        draw.text((w//2, h-80), title, fill=colors['background'], font=self._load_font(54), anchor='mm')
        draw.text((w//2+3, h-83), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 7: History Parchment Style ==========
    def template_history(self, title: str, topic: str = "HISTORY") -> Image.Image:
        """History-themed thumbnail with parchment aesthetics."""
        colors = self.PALETTES['history']
        w, h = self.THUMBNAIL_SIZE
        
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Parchment effect - aged paper color overlay
        parchment = Image.new('RGBA', (w, h), (139, 90, 43, 40))
        img.paste(parchment, (0, 0), parchment)
        
        # Decorative border
        draw.rectangle([(30, 30), (w-30, h-30)], outline=colors['accent'], width=3)
        draw.rectangle([(40, 40), (w-40, h-40)], outline=colors['accent'] + '60', width=1)
        
        # Roman numeral decoration
        numerals = ['I', 'II', 'III', 'IV', 'V']
        for i, numeral in enumerate(numerals):
            x = 80 + i * 80
            draw.text((x, h//2 - 150), numeral, fill=colors['accent'] + '40', 
                     font=self._load_font(60))
            draw.text((x, h//2 + 120), numeral, fill=colors['accent'] + '40', 
                     font=self._load_font(60))
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (250, 110)], radius=15, fill=colors['accent'])
        draw.text((70, 65), topic, fill=colors['background'], font=self._load_font(36))
        
        # Title
        draw.text((w//2, h//2), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 8: Computer Science Terminal Style ==========
    def template_cs_terminal(self, title: str, topic: str = "PROGRAMMING") -> Image.Image:
        """CS-themed thumbnail with terminal/code aesthetics."""
        colors = self.PALETTES['cs']
        w, h = self.THUMBNAIL_SIZE
        
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Terminal window
        term_x, term_y = 150, 150
        term_w, term_h = w - 300, h - 350
        draw.rounded_rectangle([(term_x, term_y), (term_x + term_w, term_y + term_h)],
                               radius=10, fill='#0D0D0D', outline=colors['primary'], width=3)
        
        # Terminal header
        draw.rectangle([(term_x, term_y), (term_x + term_w, term_y + 40)], 
                      fill=colors['primary'] + '80')
        
        # Terminal buttons
        for i, color in enumerate(['#FF5F56', '#FFBD2E', '#27CA40']):
            bx = term_x + 20 + i * 30
            draw.ellipse([(bx, term_y + 12), (bx + 16, term_y + 28)], fill=color)
        
        # Code lines
        code_lines = [
            "def learn(topic):",
            "    resources = []",
            "    while True:",
            "        knowledge += 1",
            "        return mastery",
        ]
        for i, line in enumerate(code_lines):
            y = term_y + 70 + i * 35
            draw.text((term_x + 30, y), line, fill=colors['primary'], 
                     font=self._load_font(24))
        
        # Binary text (decorative)
        binary = '01001101 10110100 01101001 11010010'
        draw.text((w//2, h - 120), binary, fill=colors['accent'] + '40', 
                 font=self._load_font(20), anchor='mm')
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (320, 110)], radius=15, fill=colors['primary'])
        draw.text((70, 65), topic, fill=colors['background'], font=self._load_font(36))
        
        # Title
        draw.text((w//2, h - 60), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 9: Question Mark Mystery Style ==========
    def template_mystery(self, title: str, topic: str = "EXPLAINED") -> Image.Image:
        """Mystery/curiosity-driven thumbnail."""
        colors = self.PALETTES['general']
        w, h = self.THUMBNAIL_SIZE
        
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Multiple question marks
        for i, q in enumerate(['?', '?', '?']):
            x = w//2 - 200 + i * 200
            y = h//2 - 100 + abs(i - 1) * 50
            size = 150 - abs(i - 1) * 30
            draw.text((x, y), q, fill=(255, 255, 255, 200 - abs(i - 1) * 60), 
                     font=self._load_font(size), anchor='mm')
        
        # Lightbulb moment effect
        draw.ellipse([(w//2 - 300, h//2 - 250), (w//2 + 300, h//2 + 100)],
                    outline=colors['accent'], width=3)
        
        # Sparks
        for angle in range(0, 360, 30):
            rad = math.radians(angle)
            sx = w//2 + int(280 * math.cos(rad))
            sy = h//2 - 75 + int(140 * math.sin(rad))
            draw.line([(w//2, h//2 - 75), (sx, sy)], fill=colors['accent'], width=2)
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (280, 110)], radius=15, fill=colors['accent'])
        draw.text((70, 65), topic, fill=colors['background'], font=self._load_font(36))
        
        # Title
        draw.text((w//2, h-80), title, fill=colors['background'], font=self._load_font(54), anchor='mm')
        draw.text((w//2+3, h-83), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 10: Comparison Style ==========
    def template_comparison(self, title: str, topic: str = "VS") -> Image.Image:
        """Comparison-themed thumbnail with VS element."""
        colors = self.PALETTES['general']
        w, h = self.THUMBNAIL_SIZE
        
        # Split background
        img = Image.new('RGB', (w, h))
        draw = ImageDraw.Draw(img)
        
        # Left side gradient
        left_grad = self.create_gradient_background(w//2, h, colors['primary'], colors['secondary'])
        img.paste(left_grad, (0, 0))
        
        # Right side gradient
        right_grad = self.create_gradient_background(w//2, h, colors['secondary'], colors['primary'])
        img.paste(right_grad, (w//2, 0))
        
        draw = ImageDraw.Draw(img)
        
        # VS circle
        draw.ellipse([(w//2 - 80, h//2 - 80), (w//2 + 80, h//2 + 80)],
                    fill=colors['accent'], outline=colors['text'], width=4)
        draw.text((w//2, h//2), "VS", fill=colors['background'], 
                 font=self._load_font(48), anchor='mm')
        
        # Dividing line
        draw.line([(w//2, 0), (w//2, h)], fill=colors['text'], width=2)
        
        # Topic badge (centered top)
        draw.rounded_rectangle([(w//2 - 100, 30), (w//2 + 100, 90)], radius=15, fill=colors['accent'])
        draw.text((w//2, 60), topic, fill=colors['background'], font=self._load_font(36), anchor='mm')
        
        # Title
        draw.text((w//2, h - 80), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 11: Step by Step Process Style ==========
    def template_steps(self, title: str, topic: str = "STEPS", num_steps: int = 3) -> Image.Image:
        """Process/steps-themed thumbnail."""
        colors = self.PALETTES['general']
        w, h = self.THUMBNAIL_SIZE
        
        img = self.create_gradient_background(w, h, colors['background'], colors['secondary'])
        draw = ImageDraw.Draw(img)
        
        # Step circles
        step_y = h // 2 - 50
        spacing = w // (num_steps + 1)
        
        for i in range(num_steps):
            x = spacing * (i + 1)
            
            # Circle
            draw.ellipse([(x - 50, step_y - 50), (x + 50, step_y + 50)],
                        fill=colors['primary'], outline=colors['accent'], width=4)
            
            # Number
            draw.text((x, step_y), str(i + 1), fill=colors['text'],
                     font=self._load_font(48), anchor='mm')
            
            # Arrow (except last)
            if i < num_steps - 1:
                arrow_x = x + 80
                draw.line([(x + 55, step_y), (arrow_x, step_y)], 
                         fill=colors['accent'], width=4)
                draw.polygon([(arrow_x, step_y), (arrow_x - 20, step_y - 15),
                             (arrow_x - 20, step_y + 15)], fill=colors['accent'])
        
        # Topic badge
        draw.rounded_rectangle([(50, 50), (220, 110)], radius=15, fill=colors['accent'])
        draw.text((70, 65), topic, fill=colors['background'], font=self._load_font(36))
        
        # Title
        draw.text((w//2, h - 80), title, fill=colors['background'], font=self._load_font(54), anchor='mm')
        draw.text((w//2+3, h-83), title, fill=colors['text'], font=self._load_font(54), anchor='mm')
        
        return img
    
    # ========== TEMPLATE 12: Minimalist Text Focus ==========
    def template_minimal(self, title: str, topic: str = "LEARN") -> Image.Image:
        """Minimalist thumbnail with focus on text."""
        colors = self.PALETTES['general']
        w, h = self.THUMBNAIL_SIZE
        
        img = Image.new('RGB', (w, h), self._hex_to_rgb(colors['background']))
        draw = ImageDraw.Draw(img)
        
        # Single accent line
        line_y = h // 3
        draw.line([(100, line_y), (w - 100, line_y)], fill=colors['accent'], width=4)
        
        # Large topic text
        draw.text((w//2, line_y - 80), topic, fill=colors['primary'],
                 font=self._load_font(120), anchor='mm')
        
        # Main title
        draw.text((w//2, h - 150), title, fill=colors['text'],
                 font=self._load_font(64), anchor='mm')
        
        # Small decorative elements
        draw.ellipse([(50, h - 80), (70, h - 60)], fill=colors['accent'])
        draw.ellipse([(w - 70, h - 80), (w - 50, h - 60)], fill=colors['accent'])
        
        return img
    
    # ========== SAVE METHODS ==========
    def save_thumbnail(self, img: Image.Image, filename: str) -> str:
        """Save thumbnail to file."""
        filepath = os.path.join(self.output_dir, filename)
        img.save(filepath, 'PNG', quality=95)
        return filepath
    
    def generate_all_templates(self, title: str, topic: str) -> List[str]:
        """Generate all template variations for a given title and topic."""
        filenames = []
        
        templates = [
            ('math_equation.png', self.template_math_equation),
            ('physics_diagram.png', self.template_physics_diagram),
            ('engineering_blueprint.png', self.template_engineering_blueprint),
            ('general_icon.png', self.template_general_icon),
            ('chemistry.png', self.template_chemistry),
            ('biology.png', self.template_biology),
            ('history.png', self.template_history),
            ('cs_terminal.png', self.template_cs_terminal),
            ('mystery.png', self.template_mystery),
            ('comparison.png', self.template_comparison),
            ('steps.png', self.template_steps),
            ('minimal.png', self.template_minimal),
        ]
        
        for filename, template_func in templates:
            try:
                img = template_func(title, topic)
                filepath = self.save_thumbnail(img, filename)
                filenames.append(filepath)
                print(f"Generated: {filepath}")
            except Exception as e:
                print(f"Error generating {filename}: {e}")
        
        return filenames


# CLI Interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate YouTube thumbnails")
    parser.add_argument('--title', '-t', default="Mastering Calculus in 10 Minutes", 
                       help='Video title')
    parser.add_argument('--topic', '-tp', default="CALCULUS", 
                       help='Topic badge text')
    parser.add_argument('--output', '-o', default='./thumbnails', 
                       help='Output directory')
    parser.add_argument('--template', '-tm', choices=[
        'math', 'physics', 'engineering', 'general', 'chemistry',
        'biology', 'history', 'cs', 'mystery', 'comparison', 'steps', 'minimal', 'all'
    ], default='all', help='Template to generate')
    
    args = parser.parse_args()
    
    generator = ThumbnailTemplates(output_dir=args.output)
    
    if args.template == 'all':
        generator.generate_all_templates(args.title, args.topic)
    else:
        template_map = {
            'math': generator.template_math_equation,
            'physics': generator.template_physics_diagram,
            'engineering': generator.template_engineering_blueprint,
            'general': generator.template_general_icon,
            'chemistry': generator.template_chemistry,
            'biology': generator.template_biology,
            'history': generator.template_history,
            'cs': generator.template_cs_terminal,
            'mystery': generator.template_mystery,
            'comparison': generator.template_comparison,
            'steps': generator.template_steps,
            'minimal': generator.template_minimal,
        }
        
        img = template_map[args.template](args.title, args.topic)
        filename = f"{args.template}_thumbnail.png"
        filepath = generator.save_thumbnail(img, filename)
        print(f"Generated: {filepath}")
