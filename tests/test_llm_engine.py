import json
import importlib
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("GEMINI_API_KEY", "test-key")
os.environ.setdefault("WORDFLOW_LOG_DIR", "/tmp/wordflow-test-logs")

from src import llm_engine


def valid_payload():
    return {
        "chunks": ["I", "want to"],
        "candidate_plan": [
            ["I", "You", "We", "They", "He", "She"],
            ["want to", "need to", "have to", "like to", "try to", "plan to"],
        ],
        "translation_plan": ["わたし", "わたしは～したい"],
    }


class FakeModels:
    def __init__(self, payload):
        self.payload = payload
        self.calls = 0

    def generate_content(self, **kwargs):
        self.calls += 1
        return type("Response", (), {"text": json.dumps(self.payload)})()


class FakeClient:
    def __init__(self, payload):
        self.models = FakeModels(payload)


class FakeTextClient:
    def __init__(self, text):
        self.models = type(
            "Models",
            (),
            {"generate_content": lambda self, **kwargs: type("Response", (), {"text": text})()},
        )()


class PuzzleGenerationTests(unittest.TestCase):
    def setUp(self):
        llm_engine._generate_puzzle_cached.clear()

    def test_extracts_fenced_json(self):
        result = llm_engine._extract_json('```json\n{"chunks":["I"]}\n```')
        self.assertEqual(result, {"chunks": ["I"]})

    def test_validation_adds_six_unique_options_and_start_translation(self):
        result = llm_engine._validated_puzzle(valid_payload())

        self.assertEqual(result["translation_plan"][0], "(Start Here)")
        self.assertEqual(len(result["translation_plan"]), 3)
        self.assertEqual(len(result["candidate_plan"][0]), 6)
        self.assertIn("I", result["candidate_plan"][0])
        self.assertEqual(
            len({word.lower() for word in result["candidate_plan"][0]}),
            6,
        )

    def test_non_english_candidate_plan_must_be_complete(self):
        payload = valid_payload()
        payload["candidate_plan"][0] = ["I", "You"]

        with self.assertRaisesRegex(ValueError, "too few valid candidates"):
            llm_engine._validated_puzzle(payload, target_lang="Japanese")

    def test_puzzle_request_is_cached(self):
        client = FakeClient(valid_payload())
        with patch.object(llm_engine, "_get_langs", return_value=("Japanese", "English")):
            first = llm_engine.generate_puzzle(client, "試したい")
            second = llm_engine.generate_puzzle(client, "試したい")

        self.assertEqual(first, second)
        self.assertEqual(client.models.calls, 1)

    def test_recalculation_rejects_changed_prefix(self):
        client = FakeClient(valid_payload())
        with patch.object(llm_engine, "_get_langs", return_value=("Japanese", "English")):
            with self.assertRaisesRegex(RuntimeError, "could not be prepared"):
                llm_engine.generate_puzzle(client, "試したい", ["They"])

    def test_model_can_explicitly_reject_an_alternative_prefix(self):
        client = FakeClient({"error": "invalid_prefix"})
        with patch.object(llm_engine, "_get_langs", return_value=("Japanese", "English")):
            with self.assertRaises(llm_engine.InvalidPuzzlePathError):
                llm_engine.generate_puzzle(client, "試したい", ["A plate of"])

    def test_exception_remains_importable_after_streamlit_hot_reload(self):
        reloaded = importlib.reload(llm_engine)
        self.assertTrue(hasattr(reloaded, "InvalidPuzzlePathError"))

    def test_learning_hint_does_not_reveal_the_next_chunk(self):
        client = FakeTextClient("The next word is See, so choose it.")
        with patch.object(llm_engine, "_get_langs", return_value=("English", "English")):
            hint = llm_engine.generate_learning_hint(
                client,
                "Let’s meet again.",
                [],
                "See",
                "",
            )

        self.assertNotIn("See", hint)

    def test_partial_translation_keeps_the_incomplete_path_available(self):
        client = FakeTextClient("あなたは～ですか")
        with patch.object(llm_engine, "_get_langs", return_value=("Japanese", "English")):
            translation = llm_engine.translate_partial_sentence(client, ["Can", "you"])

        self.assertEqual(translation, "あなたは～ですか")


if __name__ == "__main__":
    unittest.main()
