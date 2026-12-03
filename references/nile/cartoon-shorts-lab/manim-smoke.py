from manim import BLUE, Create, FadeOut, PI, Scene, Square, YELLOW


class BasicMotion(Scene):
    def construct(self):
        square = Square().set_fill(BLUE, opacity=0.8)
        self.play(Create(square), run_time=0.5)
        self.play(square.animate.rotate(PI / 4).set_color(YELLOW), run_time=0.5)
        self.play(FadeOut(square), run_time=0.5)
