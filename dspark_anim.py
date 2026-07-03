from manim import *


class DSparkExplanation(Scene):

    def construct(self):
        # Title
        title = Text("DeepSeek DSpark Mechanism", font_size=40, color=BLUE).to_edge(UP)
        subtitle = Text("Speculative Decoding (Draft & Verify)", font_size=24, color=GRAY).next_to(title, DOWN)
        self.play(Write(title), FadeIn(subtitle))
        self.wait(1)

        # 1. Create the Draft Box (The Scout)
        draft_box = Rectangle(width=3.5, height=2, color=ORANGE, fill_opacity=0.1)
        draft_box.shift(LEFT * 3)
        draft_label = Text("Draft Model\n(Tiny & Fast)", font_size=20, color=ORANGE).move_to(draft_box.get_center())

        # 2. Create the Target Box (The Judge)
        target_box = Rectangle(width=3.5, height=2, color=GREEN, fill_opacity=0.1)
        target_box.shift(RIGHT * 3)
        target_label = Text("Target Model\n(DeepSeek-V4)", font_size=20, color=GREEN).move_to(target_box.get_center())
        self.play(
            Create(draft_box), Write(draft_label),
            Create(target_box), Write(target_label)
        )
        self.wait(1)

        # 3. Simulate the Semi-Autoregressive Draft Block Generation
        tokens = ["DeepSeek", "makes", "inference", "much", "faster"]
        token_objects = VGroup(*[Text(t, font_size=22) for t in tokens]).arrange(RIGHT, buff=0.3)
        token_objects.next_to(draft_box, DOWN, buff=1.5).align_to(draft_box, LEFT)
        step_1_text = Text("Step 1: Drafts a block of tokens at once", font_size=18, color=ORANGE).to_edge(DOWN)
        self.play(Write(step_1_text))

        for i, obj in enumerate(token_objects):
            target_pos = token_objects[i].get_center()
            obj.move_to(draft_box.get_center())
            self.play(obj.animate.move_to(target_pos), run_time=0.25)
        self.wait(1)

        # 4. Simulate Parallel Verification by the Big Model
        step_2_text = Text("Step 2: Big target model verifies all in ONE parallel pass", font_size=18, color=GREEN).to_edge(DOWN)
        self.play(Transform(step_1_text, step_2_text))
        arrows = VGroup(*[Arrow(start=obj.get_top(), end=target_box.get_bottom(), stroke_width=2, color=YELLOW) for obj in token_objects])
        self.play(Create(arrows))
        self.wait(0.5)
        checkmarks = VGroup()
        for i, obj in enumerate(token_objects):
            if i < 4:
                mark = Text("✓", color=GREEN, font_size=28).next_to(obj, DOWN, buff=0.2)
            else:
                mark = Text("✗", color=RED, font_size=28).next_to(obj, DOWN, buff=0.2)
            checkmarks.add(mark)

        self.play(Write(checkmarks), run_time=1)
        self.wait(1)

        # 5. Clean up and Show Results
        final_note = Text("Result: 60-85% reduction in latency!", font_size=22, color=WHITE).to_edge(DOWN)
        self.play(FadeOut(arrows), FadeOut(step_1_text), Transform(subtitle, final_note))
        self.wait(2)
