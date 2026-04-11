"""
Manim Template: Linear Algebra - Matrices
=========================================
Educational animations for matrix operations and concepts.
Includes: matrix multiplication, transformations, determinants.

Usage:
    manim -ql linear_algebra_matrices.py SceneName
    manim -qm linear_algebra_matrices.py SceneName
"""

from manim import *
import numpy as np


class MatrixMultiplication(Scene):
    """Visualize matrix multiplication step by step."""
    
    def construct(self):
        title = Text("Matrix Multiplication", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Matrix A
        A = Matrix([
            [1, 2],
            [3, 4]
        ], bracket_h_buff=0.1, bracket_v_buff=0.1)
        A_label = Text("A", font_size=28, color=BLUE)
        A_label.next_to(A, UP)
        
        # Matrix B
        B = Matrix([
            [5, 6],
            [7, 8]
        ], bracket_h_buff=0.1, bracket_v_buff=0.1)
        B_label = Text("B", font_size=28, color=GREEN)
        B_label.next_to(B, UP)
        B.next_to(A, RIGHT, buff=1.5)
        
        # Result Matrix C
        C = Matrix([
            ["19", "22"],
            ["43", "50"]
        ], bracket_h_buff=0.1, bracket_v_buff=0.1)
        C_label = Text("C = AB", font_size=28, color=ORANGE)
        C_label.next_to(C, UP)
        C.next_to(B, RIGHT, buff=1.5)
        
        self.add(A, B, C, A_label, B_label, C_label)
        
        # Highlight first element calculation
        highlight_A = SurroundingRectangle(A.get_entries()[0:2], color=BLUE, buff=0.1)
        highlight_B = SurroundingRectangle(B.get_columns()[0], color=GREEN, buff=0.1)
        
        self.play(Create(highlight_A), Create(highlight_B))
        
        # Show dot product
        dot_calc = Tex("1·5 + 2·7 = 19", font_size=32, color=YELLOW)
        dot_calc.to_edge(DOWN)
        
        self.play(Write(dot_calc))
        self.wait(1.5)
        
        self.play(FadeOut(highlight_A), FadeOut(highlight_B), FadeOut(dot_calc))
        
        # Highlight second element
        highlight_A2 = SurroundingRectangle(Mobject(), color=BLUE, buff=0.1)
        highlight_B2 = SurroundingRectangle(Mobject(), color=GREEN, buff=0.1)
        
        # Show all calculations
        calcs = [
            "C[0,0] = 1·5 + 2·7 = 19",
            "C[0,1] = 1·6 + 2·8 = 22",
            "C[1,0] = 3·5 + 4·7 = 43",
            "C[1,1] = 3·6 + 4·8 = 50",
        ]
        
        for i, calc in enumerate(calcs):
            calc_tex = Tex(calc, font_size=24, color=ORANGE)
            calc_tex.to_edge(DOWN).shift(DOWN * (0.5 * i))
            self.add(calc_tex)
            self.wait(0.4)
        
        self.wait(2)


class MatrixTransformation(Scene):
    """Show how matrices transform shapes in 2D."""
    
    def construct(self):
        title = Text("Matrix Transformations", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Original unit square
        square = Square(side_length=1, color=BLUE, fill_opacity=0.3)
        square.move_to(LEFT * 3)
        
        # Vertices label
        verts = [
            Text("v₁", font_size=16, color=BLUE),
            Text("v₂", font_size=16, color=BLUE),
            Text("v₃", font_size=16, color=BLUE),
            Text("v₄", font_size=16, color=BLUE),
        ]
        
        for i, v in enumerate(verts):
            v.move_to(square.get_vertices()[i] + (DOWN + RIGHT) * 0.2)
        
        self.add(square, *verts)
        
        # Transformation matrix
        transform_matrix = [[2, 1], [1, 1]]
        T_label = Text("T =", font_size=28)
        T_matrix = Matrix(transform_matrix, bracket_h_buff=0.05, bracket_v_buff=0.05)
        T_matrix.next_to(T_label, RIGHT)
        T_group = Group(T_label, T_matrix)
        T_group.to_edge(LEFT).shift(RIGHT * 2 + UP * 2)
        
        self.add(T_group)
        
        # Transformed shape
        def apply_matrix(points, matrix):
            result = []
            for p in points:
                x, y = p[0], p[1]
                new_x = matrix[0][0]*x + matrix[0][1]*y
                new_y = matrix[1][0]*x + matrix[1][1]*y
                result.append([new_x, new_y, 0])
            return result
        
        original_points = [
            np.array([0, 0, 0]),
            np.array([1, 0, 0]),
            np.array([1, 1, 0]),
            np.array([0, 1, 0]),
        ]
        
        transformed_points = apply_matrix(original_points, transform_matrix)
        
        transformed_square = Polygon(*transformed_points, color=RED, fill_opacity=0.3)
        transformed_square.next_to(square, RIGHT * 4)
        
        # Labels
        t_verts = [
            Text("T·v₁", font_size=16, color=RED),
            Text("T·v₂", font_size=16, color=RED),
            Text("T·v₃", font_size=16, color=RED),
            Text("T·v₄", font_size=16, color=RED),
        ]
        
        for i, v in enumerate(t_verts):
            v.move_to(transformed_square.get_vertices()[i] + (DOWN + RIGHT) * 0.2)
        
        # Axes
        ax = Axes(
            x_range=[-1, 5, 1],
            y_range=[-1, 5, 1],
            x_length=4,
            y_length=4,
            axis_config={"include_tip": True},
        )
        ax.move_to(square.get_center() + LEFT * 0.5)
        
        ax2 = Axes(
            x_range=[-1, 5, 1],
            y_range=[-1, 5, 1],
            x_length=4,
            y_length=4,
            axis_config={"include_tip": True},
        )
        ax2.move_to(transformed_square.get_center() + LEFT * 0.5)
        
        self.add(ax, ax2)
        self.add(square, *verts, transformed_square, *t_verts)
        
        # Arrow showing transformation
        arrow = Arrow(
            square.get_right() + RIGHT * 0.5,
            transformed_square.get_left() + LEFT * 0.5,
            buff=0.3,
            color=ORANGE
        )
        arrow_label = Text("T", font_size=24, color=ORANGE)
        arrow_label.next_to(arrow, UP)
        
        self.play(Create(arrow), Write(arrow_label))
        
        self.wait(2)


class DeterminantVisualization(Scene):
    """Visualize the determinant as area scaling factor."""
    
    def construct(self):
        title = Text("Determinant: Area Scaling Factor", font_size=40)
        title.to_edge(UP)
        self.add(title)
        
        # Unit square
        original = Square(side_length=1, color=BLUE, fill_opacity=0.3)
        original_label = Text("Area = 1", font_size=20, color=BLUE)
        original_label.next_to(original, DOWN)
        original.shift(LEFT * 3)
        
        self.add(original, original_label)
        
        # Transformation
        transform = [[2, 0], [0, 2]]
        
        def apply_transform(point):
            return np.dot(point, transform)
        
        vertices = [
            np.array([0, 0, 0]),
            np.array([1, 0, 0]),
            np.array([1, 1, 0]),
            np.array([0, 1, 0]),
        ]
        
        scaled = Polygon(
            *[apply_transform(v) for v in vertices],
            color=RED,
            fill_opacity=0.3
        )
        scaled_label = Text("Area = 4", font_size=20, color=RED)
        scaled_label.next_to(scaled, RIGHT)
        
        self.add(scaled, scaled_label)
        
        # Formula
        formula = Tex(
            "\\det([[2,0],[0,2]]) = 4 \\cdot 1 = 4",
            font_size=32,
            color=ORANGE
        )
        formula.to_edge(DOWN)
        
        self.play(Write(formula))
        
        self.wait(2)


class GaussianElimination(Scene):
    """Visualize Gaussian elimination steps."""
    
    def construct(self):
        title = Text("Gaussian Elimination", font_size=44)
        title.to_edge(UP)
        self.add(title)
        
        # Augmented matrix [A|b]
        A = Matrix([
            [2, 1, 1, 8],
            [1, 3, 2, 18],
            [2, 1, 3, 12]
        ], bracket_h_buff=0.08, bracket_v_buff=0.08)
        A_label = Text("[A|b] =", font_size=24)
        A_label.next_to(A, LEFT)
        A_group = Group(A_label, A)
        A_group.move_to(UP * 1.5)
        
        self.add(A_group)
        
        # Step 1
        step1 = Tex("R_2 \\to R_2 - \\frac{1}{2}R_1", font_size=24, color=BLUE)
        step1.next_to(A_group, DOWN, buff=0.5)
        
        self.add(step1)
        
        # Highlight row 1
        highlight1 = SurroundingRectangle(A.get_brackets()[0], color=YELLOW, buff=0.05)
        
        self.wait(1)
        
        # Result after elimination
        result_label = Text("Row Echelon Form:", font_size=24, color=GREEN)
        result_label.next_to(step1, DOWN, buff=0.5)
        
        result = Matrix([
            [2, 1, 1, 8],
            [0, 2.5, 1.5, 14],
            [0, 0, 2, 4]
        ], bracket_h_buff=0.08, bracket_v_buff=0.08)
        result.next_to(result_label, DOWN, buff=0.3)
        
        self.play(Write(result), run_time=1.5)
        
        # Solution
        solution = Tex("x_1 = 1, x_2 = 2, x_3 = 4", font_size=28, color=YELLOW)
        solution.to_edge(DOWN)
        
        self.play(Write(solution))
        
        self.wait(2)


class EigenvalueVisualization(Scene):
    """Visualize eigenvalues and eigenvectors."""
    
    def construct(self):
        title = Text("Eigenvalues & Eigenvectors", font_size=40)
        title.to_edge(UP)
        self.add(title)
        
        # Matrix
        M = Matrix([[2, 1], [1, 2]], bracket_h_buff=0.1, bracket_v_buff=0.1)
        M_label = Text("A =", font_size=24)
        M_label.next_to(M, LEFT)
        M_group = Group(M_label, M)
        M_group.to_edge(UP).shift(RIGHT * 2)
        
        self.add(M_group)
        
        # Characteristic equation
        char_eq = Tex("\\det(A - \\lambda I) = 0", font_size=32, color=ORANGE)
        char_eq.move_to(UP * 2 + LEFT * 2)
        
        self.add(char_eq)
        
        # Solve
        solve = Tex("(2-\\lambda)^2 - 1 = 0 \\Rightarrow \\lambda_1 = 1, \\lambda_2 = 3", font_size=28)
        solve.next_to(char_eq, DOWN, buff=0.3)
        
        self.play(Write(solve))
        
        # Eigenvectors
        v1_label = Text("For λ₁=1:", font_size=24, color=BLUE)
        v1 = Tex("v_1 = \\begin{bmatrix} 1 \\\\ -1 \\end{bmatrix}", font_size=28, color=BLUE)
        v1_label.next_to(solve, DOWN).shift(LEFT * 2 + DOWN * 1)
        v1.next_to(v1_label, RIGHT)
        
        v2_label = Text("For λ₂=3:", font_size=24, color=RED)
        v2 = Tex("v_2 = \\begin{bmatrix} 1 \\\\ 1 \\end{bmatrix}", font_size=28, color=RED)
        v2_label.next_to(v1, DOWN)
        v2.next_to(v2_label, RIGHT)
        
        self.add(v1_label, v1, v2_label, v2)
        
        # Visualize on coordinate system
        ax = Axes(
            x_range=[-2, 3, 1],
            y_range=[-2, 3, 1],
            x_length=5,
            y_length=5,
            axis_config={"include_tip": True},
        )
        ax.move_to(DOWN * 1.5 + RIGHT * 3)
        
        self.add(ax)
        
        # Eigenvector 1 (blue)
        vec1 = Arrow(ORIGIN, ax.c2p(1, -1), color=BLUE, buff=0)
        vec1_label = Text("v₁", font_size=20, color=BLUE)
        vec1_label.next_to(vec1, DOWN)
        
        # Eigenvector 2 (red)  
        vec2 = Arrow(ORIGIN, ax.c2p(1, 1), color=RED, buff=0)
        vec2_label = Text("v₂", font_size=20, color=RED)
        vec2_label.next_to(vec2, RIGHT)
        
        self.add(vec1, vec1_label, vec2, vec2_label)
        
        self.wait(2)


if __name__ == "__main__":
    print("Available scenes:")
    print("  - MatrixMultiplication")
    print("  - MatrixTransformation")
    print("  - DeterminantVisualization")
    print("  - GaussianElimination")
    print("  - EigenvalueVisualization")
