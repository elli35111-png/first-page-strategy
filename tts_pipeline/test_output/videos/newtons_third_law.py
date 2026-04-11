"""Newton's Third Law Animation - Action-Reaction (No LaTeX Version)"""
from manim import *

class NewtonsThirdLaw(Scene):
    def construct(self):
        # Title
        title = Text("Newton's Third Law", font_size=48, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        
        # Subtitle
        subtitle = Text("For every action, there is an equal and opposite reaction", font_size=24, color=WHITE)
        subtitle.move_to(UP * 2)
        self.play(Write(subtitle))
        self.wait(1)
        
        # Two blocks interacting
        block1 = Square(side_length=1.2, color=BLUE, fill_opacity=0.6)
        block2 = Square(side_length=1.2, color=RED, fill_opacity=0.6)
        
        block1.move_to(LEFT * 2.5)
        block2.move_to(RIGHT * 2.5)
        
        label1 = Text("Mass m1", font_size=20, color=BLUE).next_to(block1, UP)
        label2 = Text("Mass m2", font_size=20, color=RED).next_to(block2, UP)
        
        self.add(block1, block2, label1, label2)
        
        # Action force (block1 on block2)
        action_arrow = Arrow(block1.get_right(), block2.get_left(), buff=0.3, color=YELLOW)
        action_label = Text("F1 on 2", font_size=20, color=YELLOW)
        action_label.next_to(action_arrow, UP)
        
        # Reaction force (block2 on block1)
        reaction_arrow = Arrow(block2.get_left(), block1.get_right(), buff=0.3, color=GREEN)
        reaction_label = Text("F2 on 1", font_size=20, color=GREEN)
        reaction_label.next_to(reaction_arrow, DOWN)
        
        self.add(action_arrow, reaction_arrow, action_label, reaction_label)
        
        # Formula
        formula = Text("F1 = -F2", font_size=40, color=ORANGE)
        formula.move_to(DOWN * 2.5)
        self.play(Write(formula))
        self.wait(1)
        
        formula2 = Text("Equal magnitude, opposite direction", font_size=22, color=YELLOW)
        formula2.next_to(formula, DOWN)
        self.play(Write(formula2))
        self.wait(2)
        
        self.play(FadeOut(title, subtitle, block1, block2, label1, label2,
                         action_arrow, reaction_arrow, action_label, reaction_label,
                         formula, formula2))

class ActionReactionDemo(Scene):
    """Demonstrate action-reaction pairs with examples"""
    def construct(self):
        title = Text("Action-Reaction Examples", font_size=44, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        
        # Example 1: Book on table
        table = Rectangle(width=4, height=0.3, color=BROWN, fill_opacity=0.7)
        table.move_to(DOWN * 0.5)
        book = Square(side_length=0.6, color=BLUE, fill_opacity=0.6)
        book.move_to(DOWN * 0.1)
        
        book_label = Text("Book", font_size=18, color=BLUE).next_to(book, LEFT)
        table_label = Text("Table", font_size=18, color=BROWN).next_to(table, RIGHT)
        
        self.add(table, book, book_label, table_label)
        
        # Forces on book
        weight_arrow = Arrow(book.get_bottom(), book.get_bottom() + DOWN * 0.8, buff=0, color=RED)
        weight_label = Text("Weight (action)", font_size=16, color=RED).next_to(weight_arrow, LEFT)
        
        normal_arrow = Arrow(book.get_top(), book.get_top() + UP * 0.8, buff=0, color=GREEN)
        normal_label = Text("Normal force (reaction)", font_size=16, color=GREEN).next_to(normal_arrow, RIGHT)
        
        self.add(weight_arrow, weight_label, normal_arrow, normal_label)
        self.wait(1.5)
        
        # Fade out first example
        self.play(FadeOut(table, book, book_label, table_label, weight_arrow, 
                         weight_label, normal_arrow, normal_label))
        
        # Example 2: Swimming
        swimmer_text = Text("Swimming Example", font_size=28, color=ORANGE)
        swimmer_text.move_to(UP * 1.5)
        self.play(Write(swimmer_text))
        
        swimmer = Circle(radius=0.4, color=BLUE, fill_opacity=0.6)
        swimmer.move_to(ORIGIN)
        swimmer_label = Text("Swimmer", font_size=18, color=BLUE).next_to(swimmer, UP)
        self.add(swimmer, swimmer_label)
        
        # Action: swimmer pushes water backward
        push_arrow = Arrow(swimmer.get_left(), swimmer.get_left() + LEFT * 1.2, buff=0, color=YELLOW)
        push_label = Text("Push water (action)", font_size=16, color=YELLOW).next_to(push_arrow, DOWN)
        
        # Reaction: water pushes swimmer forward
        prop_arrow = Arrow(swimmer.get_right(), swimmer.get_right() + RIGHT * 1.2, buff=0, color=GREEN)
        prop_label = Text("Water pushes forward (reaction)", font_size=16, color=GREEN).next_to(prop_arrow, UP)
        
        self.add(push_arrow, push_label, prop_arrow, prop_label)
        self.wait(2)
        
        # Summary
        self.play(FadeOut(title, swimmer_text, swimmer, swimmer_label,
                         push_arrow, push_label, prop_arrow, prop_label))
        
        summary = Text("Forces always come in action-reaction pairs", font_size=24, color=WHITE)
        summary.move_to(ORIGIN)
        self.play(Write(summary))
        self.wait(2)
        
        self.play(FadeOut(summary))

class MomentumTransfer(Scene):
    """Show momentum transfer in collisions"""
    def construct(self):
        title = Text("Momentum Transfer", font_size=44, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        
        # Two balls approaching
        ball1 = Circle(radius=0.5, color=BLUE, fill_opacity=0.6)
        ball2 = Circle(radius=0.5, color=RED, fill_opacity=0.6)
        
        ball1.move_to(LEFT * 3)
        ball2.move_to(RIGHT * 3)
        
        v1 = Text("v1", font_size=18, color=BLUE).next_to(ball1, LEFT)
        v2 = Text("v2", font_size=18, color=RED).next_to(ball2, RIGHT)
        
        self.add(ball1, ball2, v1, v2)
        
        # Velocity arrows
        arrow1 = Arrow(ball1.get_left(), ball1.get_left() + LEFT * 0.8, buff=0, color=BLUE)
        arrow2 = Arrow(ball2.get_right(), ball2.get_right() + RIGHT * 0.8, buff=0, color=RED)
        self.add(arrow1, arrow2)
        self.wait(1)
        
        # Collision label
        collision = Text("COLLISION!", font_size=32, color=YELLOW)
        collision.move_to(ORIGIN + UP * 1)
        self.play(Write(collision))
        self.wait(0.5)
        self.play(FadeOut(collision))
        
        # After collision - they exchange momentum (action-reaction)
        # Show forces during collision
        force_label = Text("Equal & Opposite Forces", font_size=24, color=ORANGE)
        force_label.move_to(ORIGIN + UP * 1.5)
        self.play(Write(force_label))
        
        # Action-reaction force arrows at collision point
        action = Arrow(LEFT * 0.5, ORIGIN, buff=0, color=YELLOW)
        reaction = Arrow(RIGHT * 0.5, ORIGIN, buff=0, color=GREEN)
        
        action_label = Text("F on ball2", font_size=16, color=YELLOW).next_to(action, UP)
        reaction_label = Text("F on ball1", font_size=16, color=GREEN).next_to(reaction, DOWN)
        
        self.add(action, reaction, action_label, reaction_label)
        self.wait(2)
        
        self.play(FadeOut(title, ball1, ball2, v1, v2, arrow1, arrow2,
                         force_label, action, reaction, action_label, reaction_label))

if __name__ == "__main__":
    pass
