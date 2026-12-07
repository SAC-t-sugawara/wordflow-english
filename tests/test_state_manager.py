import unittest
from unittest.mock import patch

from src import state_manager
from src.language_utils import join_chunks


class SessionState(dict):
    __getattr__ = dict.get
    __setattr__ = dict.__setitem__


class StateManagerTests(unittest.TestCase):
    def setUp(self):
        self.state = SessionState()
        self.patch = patch.object(state_manager.st, "session_state", self.state)
        self.patch.start()
        state_manager.init_session_state()

    def tearDown(self):
        self.patch.stop()

    def test_start_puzzle_sets_first_candidates_and_translation(self):
        puzzle = {
            "chunks": ["I", "want to"],
            "candidate_plan": [["I", "You"], ["want to", "need to"]],
            "translation_plan": ["(Start Here)", "わたし", "わたしはしたい"],
        }

        state_manager.start_puzzle(
            "試したい",
            "Japanese (日本語)",
            "English (英語)",
            puzzle,
        )

        self.assertEqual(self.state.step, 1)
        self.assertEqual(self.state.candidates, ["I", "You"])
        self.assertEqual(self.state.translation, "(Start Here)")
        self.assertEqual(self.state.ghost_text, "I")

    def test_local_step_advances_without_changing_route(self):
        puzzle = {
            "chunks": ["I", "want to"],
            "candidate_plan": [["I", "You"], ["want to", "need to"]],
            "translation_plan": ["(Start Here)", "わたし", "わたしはしたい"],
        }
        state_manager.start_puzzle(
            "試したい",
            "Japanese (日本語)",
            "English (英語)",
            puzzle,
        )

        self.state.current_sentence.append("I")
        state_manager.sync_local_step()

        self.assertEqual(self.state.candidates, ["want to", "need to"])
        self.assertEqual(self.state.translation, "わたし")
        self.assertEqual(self.state.ghost_text, "want to")

    def test_reset_preserves_languages_and_returns_to_input_screen(self):
        self.state.source_lang = "Korean (韓国語)"
        self.state.target_lang = "Chinese (中国語)"
        self.state.step = 2
        self.state.goal_text = "学習"

        state_manager.reset_session_state()

        self.assertEqual(self.state.step, 0)
        self.assertEqual(self.state.source_lang, "Korean (韓国語)")
        self.assertEqual(self.state.target_lang, "Chinese (中国語)")
        self.assertEqual(self.state.goal_text, "")

    def test_join_chunks_respects_target_language_spacing(self):
        self.assertEqual(join_chunks(["私", "です"], "Japanese (日本語)"), "私です")
        self.assertEqual(join_chunks(["I", "am"], "English (英語)"), "I am")

    def test_wrong_candidate_keeps_sentence_and_sets_friendly_feedback(self):
        self.state.current_sentence = []
        self.state.correct_words = ["I", "want"]
        self.state.candidate_plan = [["I", "You"], ["want", "need"]]
        self.state.translation_plan = ["(Start Here)", "わたし", "わたしは欲しい"]

        accepted = state_manager.select_candidate("You")

        self.assertFalse(accepted)
        self.assertEqual(self.state.current_sentence, [])
        self.assertEqual(
            self.state.selection_feedback,
            "その選び方では目標の意味が変わります。「You」を見直すか、Supportでヒントを開いてください。",
        )
        self.assertEqual(self.state.last_selected_chunk, "")

    def test_correct_candidate_advances_without_ai_recalculation(self):
        self.state.current_sentence = []
        self.state.correct_words = ["I", "want"]
        self.state.candidate_plan = [["I", "You"], ["want", "need"]]
        self.state.translation_plan = ["(Start Here)", "わたし", "わたしは欲しい"]
        self.state.show_ghost = True

        accepted = state_manager.select_candidate("I")

        self.assertTrue(accepted)
        self.assertEqual(self.state.current_sentence, ["I"])
        self.assertEqual(self.state.selection_feedback, "")
        self.assertEqual(self.state.last_selected_chunk, "I")
        self.assertFalse(self.state.show_ghost)
        self.assertEqual(self.state.candidates, ["want", "need"])


if __name__ == "__main__":
    unittest.main()
