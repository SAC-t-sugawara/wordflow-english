import copy

import streamlit as st

from src.language_utils import join_chunks, learning_hint


SESSION_DEFAULTS = {
    "step": 0,
    "source_lang": "Japanese (日本語)",
    "target_lang": "English (英語)",
    "goal_text": "",
    "current_sentence": [],
    "candidates": [],
    "candidate_plan": [],
    "translation_plan": [],
    "ghost_text": "",
    "translation": "",
    "show_ghost": False,
    "correct_words": [],
    "feedback": "",
    "error_message": "",
    "selection_feedback": "",
    "last_selected_chunk": "",
    "last_rejected_chunk": "",
    "support_hint": "",
    "support_translation_visible": False,
    "processing": False,
}


def init_session_state():
    for key, value in SESSION_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = copy.deepcopy(value)

    # Keep compatibility for sessions opened with the previous key name.
    if not st.session_state.goal_text and st.session_state.get("japanese_goal"):
        st.session_state.goal_text = st.session_state.japanese_goal


def clear_puzzle_state():
    for key in SESSION_DEFAULTS:
        if key not in {"step", "source_lang", "target_lang"}:
            st.session_state[key] = copy.deepcopy(SESSION_DEFAULTS[key])


def start_puzzle(goal_text: str, source_lang: str, target_lang: str, puzzle: dict):
    st.session_state.goal_text = goal_text
    st.session_state.source_lang = source_lang
    st.session_state.target_lang = target_lang
    st.session_state.current_sentence = []
    st.session_state.correct_words = list(puzzle["chunks"])
    st.session_state.candidate_plan = list(puzzle["candidate_plan"])
    st.session_state.translation_plan = list(puzzle["translation_plan"])
    st.session_state.feedback = ""
    st.session_state.show_ghost = False
    st.session_state.error_message = ""
    st.session_state.selection_feedback = ""
    st.session_state.last_selected_chunk = ""
    st.session_state.last_rejected_chunk = ""
    st.session_state.support_hint = ""
    st.session_state.support_translation_visible = False
    st.session_state.processing = False
    sync_local_step()
    st.session_state.step = 1


def sync_local_step():
    step_index = len(st.session_state.current_sentence)
    correct_words = st.session_state.correct_words
    target_lang = st.session_state.get("target_lang", SESSION_DEFAULTS["target_lang"])

    if step_index < len(st.session_state.candidate_plan):
        st.session_state.candidates = list(st.session_state.candidate_plan[step_index])
    else:
        st.session_state.candidates = []

    if step_index < len(st.session_state.translation_plan):
        st.session_state.translation = st.session_state.translation_plan[step_index]
    else:
        st.session_state.translation = join_chunks(
            st.session_state.current_sentence,
            target_lang,
        )

    if step_index < len(correct_words):
        st.session_state.ghost_text = join_chunks(
            correct_words[step_index:step_index + 1],
            target_lang,
        )
    else:
        st.session_state.ghost_text = "🎉 Complete!"


def select_candidate(word: str) -> bool:
    step_index = len(st.session_state.current_sentence)
    if step_index >= len(st.session_state.correct_words):
        return False

    expected = st.session_state.correct_words[step_index]
    if word.casefold() != expected.casefold():
        st.session_state.selection_feedback = learning_hint(
            st.session_state.get("source_lang", SESSION_DEFAULTS["source_lang"]),
            kind="feedback",
            word=word,
        )
        st.session_state.last_rejected_chunk = word
        st.session_state.last_selected_chunk = ""
        return False

    st.session_state.current_sentence.append(word)
    st.session_state.selection_feedback = ""
    st.session_state.last_selected_chunk = word
    st.session_state.last_rejected_chunk = ""
    st.session_state.support_hint = ""
    st.session_state.show_ghost = False
    sync_local_step()
    return True


def reset_session_state():
    source_lang = st.session_state.get("source_lang", SESSION_DEFAULTS["source_lang"])
    target_lang = st.session_state.get("target_lang", SESSION_DEFAULTS["target_lang"])
    clear_puzzle_state()
    st.session_state.step = 0
    st.session_state.source_lang = source_lang
    st.session_state.target_lang = target_lang