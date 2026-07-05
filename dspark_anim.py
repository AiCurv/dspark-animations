from manim import *


class DSparkVersusTraditional(Scene):

    def construct(self):

        # Overall Title
        title = Text("How DSpark Optimizes Inference", font_size=36, color=BLUE).to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        # ---------------------------------------------------------------------
        # SECTION 1: TRADITIONAL METHOD (TOP HALF)
        # ---------------------------------------------------------------------
        trad_title = Text("Traditional Autoregressive (1 by 1)", font_size=20, color=RED).shift(UP * 1.5).to_edge(LEFT)
        trad_box = Rectangle(width=2.5, height=1.2, color=RED, fill_opacity=0.05).next_to(trad_title, RIGHT, buff=0.5)
        trad_label = Text("Large LLM\nPass", font_size=14, color=RED).move_to(trad_box.get_center())

        self.play(FadeIn(trad_title), Create(trad_box), Write(trad_label))

        tokens_text = ["DeepSeek", "makes", "inference", "much", "faster"]
        trad_tokens = VGroup(*[Text(t, font_size=18) for t in tokens_text]).arrange(RIGHT, buff=0.25).shift(UP * 0.3).to_edge(LEFT, buff=1.0)

        # Animate traditional pass: Compute -> Output -> Compute -> Output
        for i, token in enumerate(trad_tokens):
            # Capture the final resting position BEFORE moving the token
            target_pos = trad_tokens[i].get_center()
            # Highlight the heavy model working
            self.play(trad_box.animate.set_fill(RED, opacity=0.4), run_time=0.15)
            token.move_to(trad_box.get_center())
            self.play(
                token.animate.move_to(target_pos),
                trad_box.animate.set_fill(RED, opacity=0.05),
                run_time=0.3
            )
        self.wait(1)

        # Divider line
        divider = Line(LEFT * 7, RIGHT * 7, color=GREY).shift(DOWN * 0.5)
        self.play(Create(divider))

        # ---------------------------------------------------------------------
        # SECTION 2: DSPARK METHOD (BOTTOM HALF)
        # ---------------------------------------------------------------------
        dspark_title = Text("DeepSeek DSpark (Parallel Block Verify)", font_size=20, color=GREEN).shift(DOWN * 1.2).to_edge(LEFT)

        draft_box = Rectangle(width=2.0, height=1.0, color=ORANGE, fill_opacity=0.05).shift(DOWN * 2.2).to_edge(LEFT, buff=1.0)
        draft_label = Text("Draft Head\n(Fast Scout)", font_size=12, color=ORANGE).move_to(draft_box.get_center())

        target_box = Rectangle(width=2.0, height=1.0, color=GREEN, fill_opacity=0.05).next_to(draft_box, RIGHT, buff=1.5)
        target_label = Text("Target LLM\n(Parallel Judge)", font_size=12, color=GREEN).move_to(target_box.get_center())
        self.play(FadeIn(dspark_title), Create(draft_box), Write(draft_label), Create(target_box), Write(target_label))

        # Generate a block of tokens from the draft head simultaneously
        dspark_tokens = VGroup(*[Text(t, font_size=18) for t in tokens_text]).arrange(RIGHT, buff=0.25).shift(DOWN * 3.2).to_edge(LEFT, buff=1.0)

        # Fast burst draft phase
        self.play(draft_box.animate.set_fill(ORANGE, opacity=0.4), run_time=0.2)
        self.play(
            LaggedStart(*[FadeIn(t, target_position=t.get_center()) for t in dspark_tokens], lag_ratio=0.1),
            draft_box.animate.set_fill(ORANGE, opacity=0.05),
            run_time=0.6
        )
        self.wait(0.5)

        # Show verification paths targeting the main model all at once
        arrows = VGroup(*[Arrow(start=t.get_top(), end=target_box.get_bottom(), stroke_width=1.5, color=YELLOW) for t in dspark_tokens])
        self.play(target_box.animate.set_fill(GREEN, opacity=0.4), Create(arrows), run_time=0.4)
        self.wait(0.5)

        # Exact Speculative Decoding Cascade Rejection Logic:
        # Let's fail at token index 3 ("much"). Therefore, index 3 and 4 must both be rejected.
        checkmarks = VGroup()
        for i, t in enumerate(dspark_tokens):
            if i < 3:  # "DeepSeek", "makes", "inference" pass
                mark = Text("✓", color=GREEN, font_size=22).next_to(t, DOWN, buff=0.15)
            else:  # "much" fails, which cascade-kills "faster" automatically
                mark = Text("✗", color=RED, font_size=22).next_to(t, DOWN, buff=0.15)
                t.set_color(RED)  # visually color the killed tokens red
            checkmarks.add(mark)

        self.play(Write(checkmarks))
        self.play(target_box.animate.set_fill(GREEN, opacity=0.05), FadeOut(arrows), run_time=0.3)
        self.wait(1)

        # Explanatory caption (use GREY_A — the American GRAY_A does not exist in Manim CE)
        explanation = Text(
            "Token 4 failed validation, cascading automatic rejection to all following tokens.",
            font_size=13, color=GREY_A
        ).to_edge(DOWN, buff=0.2)

        self.play(Write(explanation))
        self.wait(2.5)
