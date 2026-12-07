import os
import random
import logging
import json
import re
from datetime import datetime
import streamlit as st

from google import genai
from google.genai import types

from src.distractor_manager import get_distractors
from src.language_utils import join_chunks, learning_hint

# --- ログ設定などは変更なし ---
LOG_DIR = os.environ.get("WORDFLOW_LOG_DIR", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

error_logger = logging.getLogger("app_error")
error_logger.setLevel(logging.ERROR)
if not error_logger.handlers:
    eh = logging.FileHandler(os.path.join(LOG_DIR, "error.log"), encoding="utf-8")
    eh.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    error_logger.addHandler(eh)

analytics_logger = logging.getLogger("analytics")
analytics_logger.setLevel(logging.INFO)
if not analytics_logger.handlers:
    ah = logging.FileHandler(os.path.join(LOG_DIR, "analytics.jsonl"), encoding="utf-8")
    ah.setFormatter(logging.Formatter('%(message)s'))
    analytics_logger.addHandler(ah)


class InvalidPuzzlePathError(Exception):
    """The selected alternative cannot form a natural translation."""


def log_event(process_name: str, input_data: dict, output_data: dict | None = None):
    try:
        def summarize(value):
            if isinstance(value, str):
                return {"characters": len(value)}
            if isinstance(value, list):
                return {"items": len(value)}
            if isinstance(value, dict):
                return {key: summarize(item) for key, item in value.items()}
            return value

        record = {
            "timestamp": datetime.now().isoformat(),
            "process": process_name,
            "input": summarize(input_data),
            "output": summarize(output_data or {}),
        }
        analytics_logger.info(json.dumps(record, ensure_ascii=False))
    except Exception as e:
        error_logger.error(f"ログ記録中にエラー発生: {e}")

# --- API設定も変更なし ---
API_KEY = None
try:
    API_KEY = st.secrets.get("GEMINI_API_KEY")
except Exception:
    pass

if not API_KEY:
    API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    st.error("Gemini APIキーが設定されていません。.streamlit/secrets.toml を確認してください。")
    st.stop()

client = genai.Client(api_key=API_KEY)

MODEL_NAME = None
try:
    MODEL_NAME = st.secrets.get("GEMINI_MODEL_NAME")
except Exception:
    pass

if not MODEL_NAME:
    MODEL_NAME = os.environ.get("GEMINI_MODEL_NAME")

if not MODEL_NAME:
    MODEL_NAME = "gemini-3.5-flash"

@st.cache_resource
def load_model():
    return client

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 🌐 多言語対応された関数群（セッションから言語を取得）
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def _get_langs():
    """セッションから現在の言語の英語名（Japanese, English等）を取得する補助関数"""
    src = st.session_state.get("source_lang", "Japanese (日本語)").split(" ")[0]
    tgt = st.session_state.get("target_lang", "English (英語)").split(" ")[0]
    return src, tgt

def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    fenced = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, re.DOTALL)
    if fenced:
        cleaned = fenced.group(1)
    return json.loads(cleaned)


def _validated_puzzle(payload: dict, target_lang: str = "English") -> dict:
    chunks = payload.get("chunks")
    candidates = payload.get("candidate_plan")
    translations = payload.get("translation_plan")

    if not isinstance(chunks, list) or not 1 <= len(chunks) <= 50:
        raise ValueError("Invalid puzzle chunk list")
    chunks = [str(chunk).strip() for chunk in chunks if str(chunk).strip()]
    if not chunks:
        raise ValueError("Puzzle contains no chunks")

    if not isinstance(candidates, list):
        candidates = []
    if not isinstance(translations, list):
        translations = []

    candidate_plan = []
    for index, correct_chunk in enumerate(chunks):
        raw_options = candidates[index] if index < len(candidates) else []
        if not isinstance(raw_options, list):
            raw_options = []
        options = []
        for option in raw_options:
            normalized = str(option).strip()
            if normalized and normalized.lower() not in {
                existing.lower() for existing in options
            }:
                options.append(normalized)
        options = [option for option in options if option.lower() != correct_chunk.lower()]
        options = options[:5]
        if len(options) < 5 and target_lang == "English":
            for distractor in get_distractors(correct_chunk):
                if len(options) >= 5:
                    break
                if distractor.lower() != correct_chunk.lower() and distractor.lower() not in {
                    option.lower() for option in options
                }:
                    options.append(distractor)
        if len(options) < 5:
            raise ValueError(f"Step {index + 1} contains too few valid candidates")
        options.append(correct_chunk)
        random.shuffle(options)
        candidate_plan.append(options)

    translation_plan = ["(Start Here)"]
    for index in range(len(chunks) + 1):
        if index == 0:
            continue
        if index - 1 < len(translations) and str(translations[index - 1]).strip():
            translation_plan.append(str(translations[index - 1]).strip())
        else:
            translation_plan.append("")

    return {
        "chunks": chunks,
        "candidate_plan": candidate_plan,
        "translation_plan": translation_plan[:len(chunks) + 1],
    }


def generate_puzzle(client_obj, goal_text: str, prefix: list[str] | None = None) -> dict:
    """Generate the complete expected route in one request for instant choices."""
    src_lang, tgt_lang = _get_langs()
    return _generate_puzzle_cached(
        client_obj,
        goal_text,
        tuple(prefix or []),
        src_lang,
        tgt_lang,
        MODEL_NAME,
    )


@st.cache_data(ttl=600, max_entries=100, show_spinner=False)
def _generate_puzzle_cached(
    _client_obj,
    goal_text: str,
    prefix_parts: tuple[str, ...],
    src_lang: str,
    tgt_lang: str,
    model_name: str,
) -> dict:
    prefix = list(prefix_parts)
    prefix_text = join_chunks(prefix, tgt_lang)
    continuation_rule = (
        f'- The first {len(prefix)} chunks must reproduce this exact existing prefix: "{prefix_text}"\n'
        if prefix
        else ""
    )
    prompt = f"""Create a language puzzle from {src_lang} to {tgt_lang}.

Goal: {goal_text}

Return one valid JSON object only, with this exact shape:
{{
  "chunks": ["natural chunk in {tgt_lang}", "..."],
  "candidate_plan": [["five plausible distractors plus the correct chunk for step 1"], ["..."]],
  "translation_plan": ["{src_lang} translation after each chosen chunk, in order"]
}}

Rules:
{continuation_rule}- "chunks" forms one natural complete translation.
- Split normal sentences into 1-3 word chunks. For diary entries or text longer than 180
  characters, prefer 2-5 word chunks and keep the complete puzzle within 35 steps.
- Each step in "candidate_plan" must correspond to the chunk at the same index.
- Each candidate list must contain exactly six short options, including the correct chunk.
- Candidates must be plausible mistakes in the current grammatical position.
- Distractors must not be another natural translation of the goal. If a candidate such as
  "Can" could correctly replace "Do", do not include it as a distractor.
- "translation_plan" must have one natural {src_lang} translation for every chunk prefix.
- When an existing prefix is provided but cannot become a natural and correct translation,
  return only {{"error": "invalid_prefix"}} instead of inventing an unnatural continuation.
- Do not include explanations, Markdown, or a code fence.
"""

    try:
        response = _client_obj.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=6000,
                response_mime_type="application/json",
            ),
        )
        payload = _extract_json(response.text)
        if payload.get("error") == "invalid_prefix":
            raise InvalidPuzzlePathError("The selected prefix is not a valid route")
        puzzle = _validated_puzzle(payload, target_lang=tgt_lang)
        if prefix and [
            chunk.lower() for chunk in puzzle["chunks"][:len(prefix)]
        ] != [chunk.lower() for chunk in prefix]:
            raise ValueError("Recalculated puzzle does not preserve the current sentence")
        translations = puzzle["translation_plan"]
        if any(not translation for translation in translations[1:]):
            raise ValueError("Puzzle translations are incomplete")
        log_event(
            "generate_puzzle",
            {"goal": goal_text, "src": src_lang, "tgt": tgt_lang},
            {"chunks": puzzle["chunks"], "steps": puzzle["candidate_plan"]},
        )
        return puzzle
    except InvalidPuzzlePathError:
        raise
    except Exception as e:
        error_logger.error(f"Gemini API Error (generate_puzzle): {e}")
        raise RuntimeError("The puzzle could not be prepared. Please try again.") from e


def generate_feedback(client_obj, goal_text, sentence_words, is_complete: bool = True):
    src_lang, tgt_lang = _get_langs()
    user_sentence = join_chunks(sentence_words, tgt_lang)
    if not user_sentence:
        return "No sentence created."

    completion_status = (
        "The learner has completed the intended puzzle."
        if is_complete
        else "The learner stopped midway and wants feedback on this partial sentence."
    )
    prompt = f"""You are a strict but friendly language teacher.
The user tried to translate the {src_lang} "Goal" into {tgt_lang}, but their "Sentence" might be completely wrong.
Score their sentence (0-100), explain the mistakes clearly in {src_lang}, and MUST provide the correct translation in {tgt_lang}.
{completion_status}
If it is partial, say what is already good, what is missing, and how the sentence could continue.
IMPORTANT: Start your response exactly with "【Score & Feedback】".

Goal ({src_lang}): {goal_text}
Sentence ({tgt_lang}): {user_sentence}
Teacher: """

    try:
        response = client_obj.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.3, max_output_tokens=250)
        )
        feedback = response.text.strip()
    except Exception as e:
        error_logger.error(f"Gemini API Error (generate_feedback): {e}")
        feedback = "【Score & Feedback】\nCommunication error occurred."

    log_event("generate_feedback", {"goal": goal_text, "sentence": user_sentence}, {"feedback": feedback})
    return feedback


def generate_learning_hint(
    client_obj,
    goal_text: str,
    current_sentence: list[str],
    next_chunk: str,
    rejected_chunk: str = "",
) -> str:
    src_lang, tgt_lang = _get_langs()
    source_label = st.session_state.get("source_lang", "English (英語)")
    current_text = join_chunks(current_sentence, tgt_lang)
    prompt = f"""You are a language-learning coach.
Give one gentle learning hint in {src_lang}. The learner is translating this goal:
{goal_text}

Their current {tgt_lang} sentence is:
{current_text or "(not started)"}

The next correct chunk is:
{next_chunk}

The learner most recently tried:
{rejected_chunk or "(none)"}

Rules:
- Use 1-2 short sentences in {src_lang}.
- Guide the learner to notice the grammatical role, word order, or relationship to the goal.
- Do NOT reveal the next chunk, its first letter, any candidate text, or the full answer.
- Do not explain every choice. Give only the smallest useful nudge.
- Avoid technical terminology unless it is essential.
"""
    try:
        response = client_obj.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.25,
                max_output_tokens=120,
            ),
        )
        hint = response.text.strip()
        if next_chunk and re.search(
            rf"(?i)(?<!\w){re.escape(next_chunk)}(?!\w)",
            hint,
        ):
            return learning_hint(source_label, kind="action")
        log_event(
            "generate_learning_hint",
            {"goal": goal_text, "current": current_text, "rejected": rejected_chunk},
            {"hint": hint},
        )
        return hint
    except Exception as e:
        error_logger.error(f"Gemini API Error (learning_hint): {e}")
        return learning_hint(source_label, kind="retry")


def translate_partial_sentence(
    client_obj,
    sentence_words: list[str],
) -> str:
    src_lang, tgt_lang = _get_langs()
    sentence = join_chunks(sentence_words, tgt_lang)
    if not sentence:
        return "(Start Here)"

    prompt = f"""Translate this incomplete {tgt_lang} sentence into {src_lang}.
Keep the incompleteness visible instead of completing it for the learner.
Output only one short {src_lang} translation line.

{tgt_lang}: {sentence}
{src_lang}: """
    try:
        response = client_obj.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.15,
                max_output_tokens=80,
            ),
        )
        translation = response.text.strip()
        log_event(
            "translate_partial_sentence",
            {"sentence": sentence, "src": src_lang, "tgt": tgt_lang},
            {"translation": translation},
        )
        return translation
    except Exception as e:
        error_logger.error(f"Gemini API Error (translate_partial): {e}")
        return learning_hint(
            st.session_state.get("source_lang", "English (英語)"),
            kind="retry",
        )
