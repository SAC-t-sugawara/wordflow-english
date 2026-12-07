import html
import urllib.parse

import streamlit as st

from responsive import columns_nowrap
from src.components.goal_ui import render_current_goal
from src.components.trans_ui import render_translation_area
from src.llm_engine import (
    InvalidPuzzlePathError,
    generate_feedback,
    generate_learning_hint,
    generate_puzzle,
    translate_partial_sentence,
)
from src.language_utils import join_chunks, learning_hint
from src.state_manager import reset_session_state, select_candidate, sync_local_step


def _rerun_fragment():
    try:
        st.rerun(scope="fragment")
    except TypeError:
        st.rerun()


def _replace_route(llm):
    current_sentence = list(st.session_state.current_sentence)
    correct_words = st.session_state.correct_words
    is_on_route = (
        len(current_sentence) <= len(correct_words)
        and all(
            current.lower() == expected.lower()
            for current, expected in zip(current_sentence, correct_words)
        )
    )
    if is_on_route:
        sync_local_step()
        return True

    st.session_state.error_message = ""
    st.session_state.selection_feedback = ""
    try:
        puzzle = generate_puzzle(llm, st.session_state.goal_text, current_sentence)
    except (InvalidPuzzlePathError, RuntimeError):
        st.session_state.route_is_fallback = True
        st.session_state.error_message = ""
        sync_local_step()
        st.session_state.translation = translate_partial_sentence(llm, current_sentence)
        st.session_state.selection_feedback = learning_hint(
            st.session_state.get("source_lang", "English (英語)"),
            kind="action",
        )
        return True

    st.session_state.correct_words = puzzle["chunks"]
    st.session_state.candidate_plan = puzzle["candidate_plan"]
    st.session_state.translation_plan = puzzle["translation_plan"]
    st.session_state.route_is_fallback = False
    sync_local_step()
    st.toast("A new continuation is ready.", icon="🔄")
    return True


def _try_alternative(llm, word: str) -> bool:
    source_lang = st.session_state.get("source_lang", "Japanese (日本語)")
    previous_sentence = list(st.session_state.current_sentence)
    alternative_sentence = previous_sentence + [word]
    try:
        puzzle = generate_puzzle(llm, st.session_state.goal_text, alternative_sentence)
    except InvalidPuzzlePathError:
        st.session_state.current_sentence = alternative_sentence
        st.session_state.route_is_fallback = True
        sync_local_step()
        st.session_state.translation = translate_partial_sentence(llm, alternative_sentence)
        st.session_state.selection_feedback = learning_hint(
            source_lang,
            kind="feedback",
            word=word,
        )
        st.session_state.last_selected_chunk = word
        st.session_state.last_rejected_chunk = word
        st.session_state.support_hint = ""
        st.session_state.show_ghost = False
        st.session_state.error_message = ""
        if len(st.session_state.current_sentence) >= len(st.session_state.correct_words):
            st.session_state.selection_feedback = ""
        return True
    except RuntimeError:
        st.session_state.current_sentence = alternative_sentence
        st.session_state.route_is_fallback = True
        sync_local_step()
        st.session_state.translation = translate_partial_sentence(llm, alternative_sentence)
        st.session_state.selection_feedback = learning_hint(
            source_lang,
            kind="retry",
        )
        st.session_state.last_selected_chunk = word
        st.session_state.last_rejected_chunk = word
        st.session_state.support_hint = ""
        st.session_state.show_ghost = False
        st.session_state.error_message = ""
        if len(st.session_state.current_sentence) >= len(st.session_state.correct_words):
            st.session_state.selection_feedback = ""
        return True

    st.session_state.current_sentence = alternative_sentence
    st.session_state.correct_words = puzzle["chunks"]
    st.session_state.candidate_plan = puzzle["candidate_plan"]
    st.session_state.translation_plan = puzzle["translation_plan"]
    st.session_state.error_message = ""
    st.session_state.selection_feedback = ""
    st.session_state.last_selected_chunk = word
    st.session_state.last_rejected_chunk = ""
    st.session_state.support_hint = ""
    st.session_state.show_ghost = False
    st.session_state.route_is_fallback = False
    sync_local_step()
    st.toast("That works too — continuing with your sentence.", icon="✅")
    return True


def _append_fallback_choice(llm, word: str):
    st.session_state.current_sentence.append(word)
    sync_local_step()
    st.session_state.translation = translate_partial_sentence(
        llm,
        st.session_state.current_sentence,
    )
    st.session_state.route_is_fallback = True
    st.session_state.selection_feedback = ""
    st.session_state.last_selected_chunk = word
    st.session_state.last_rejected_chunk = word
    st.session_state.show_ghost = False
    st.session_state.support_hint = ""
    st.session_state.error_message = ""
    if len(st.session_state.current_sentence) >= len(st.session_state.correct_words):
        st.session_state.selection_feedback = ""


@st.fragment
def render_puzzle_area(llm):
    target_lang = st.session_state.get("target_lang", "English (英語)")
    with st.container(key="workspace-header"):
        progress = min(
            len(st.session_state.current_sentence),
            len(st.session_state.correct_words),
        )
        total = max(len(st.session_state.correct_words), 1)
        col_info, col_new = st.columns([4, 2], gap="small")
        with col_info:
            st.markdown(
                f"<div class='wf-progress-label'>PUZZLE IN PROGRESS · {progress}/{total}</div>",
                unsafe_allow_html=True,
            )
            st.progress(progress / total)
        with col_new:
            if st.button("New puzzle", use_container_width=True):
                reset_session_state()
                st.session_state.pop("input_text_key", None)
                st.rerun()

    with st.container(key="puzzle-layout"):
        overview, game = st.columns([2, 5], gap="large")
        with overview:
            with st.container(key="goal-panel", border=True):
                render_current_goal()
            with st.container(key="translation-panel", border=True):
                render_translation_area()

        with game:
            with st.container(key="puzzle-card", border=True):
                st.markdown("<div class='wf-section-label'>YOUR SENTENCE</div>", unsafe_allow_html=True)
                if st.session_state.last_selected_chunk:
                    st.markdown(
                        (
                            "<div class='wf-step-badge'>"
                            "✓ Added <strong>"
                            f"{html.escape(st.session_state.last_selected_chunk)}"
                            "</strong></div>"
                        ),
                        unsafe_allow_html=True,
                    )
                current = html.escape(
                    join_chunks(
                        st.session_state.current_sentence,
                        target_lang,
                    )
                )
                ghost = (
                    html.escape(st.session_state.ghost_text)
                    if st.session_state.show_ghost
                    else ""
                )
                st.markdown(
                    f"""
                    <div class="wf-sentence" aria-live="polite">
                        <span class="wf-sentence-current">{current or "Start with a phrase below"}</span>
                        <span class="wf-sentence-ghost">{(" " + ghost) if ghost else ""}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if st.session_state.error_message:
                    st.error(st.session_state.error_message)
                    if st.button("Try to continue again", use_container_width=True):
                        with st.spinner("Recalculating the next step…"):
                            _replace_route(llm)
                        _rerun_fragment()

                if st.session_state.selection_feedback:
                    st.markdown(
                        f"<div class='wf-selection-feedback'>💡 {html.escape(st.session_state.selection_feedback)}</div>",
                        unsafe_allow_html=True,
                    )

                if st.session_state.candidates:
                    st.markdown(
                        "<div class='wf-section-label wf-choose-label'>CHOOSE THE NEXT CHUNK</div>",
                        unsafe_allow_html=True,
                    )
                    candidates = st.session_state.candidates
                    with st.container(key="candidates"):
                        for index in range(0, len(candidates), 2):
                            row = candidates[index:index + 2]
                            columns = columns_nowrap(len(row), gap="small")
                            for column, word in zip(columns, row):
                                with column:
                                    if st.button(
                                        word,
                                        key=f"candidate_{len(st.session_state.current_sentence)}_{index}_{word}",
                                        use_container_width=True,
                                    ):
                                        if st.session_state.route_is_fallback:
                                            with st.spinner("Updating the meaning…"):
                                                _append_fallback_choice(llm, word)
                                        elif not select_candidate(word):
                                            with st.spinner("Checking if that sentence also works…"):
                                                _try_alternative(llm, word)
                                        _rerun_fragment()
                elif not st.session_state.error_message:
                    st.success("Your sentence has reached the end. Review it or finish the puzzle.")

                with st.container(key="actions"):
                    undo_col, hint_col, finish_col = columns_nowrap(3, gap="small")
                    with undo_col:
                        if st.button(
                            "↶ Undo",
                            use_container_width=True,
                            disabled=not st.session_state.current_sentence,
                        ):
                            st.session_state.current_sentence.pop()
                            st.session_state.error_message = ""
                            st.session_state.selection_feedback = ""
                            st.session_state.last_selected_chunk = ""
                            st.session_state.last_rejected_chunk = ""
                            if st.session_state.route_is_fallback:
                                sync_local_step()
                                st.session_state.translation = translate_partial_sentence(
                                    llm,
                                    st.session_state.current_sentence,
                                )
                            else:
                                _replace_route(llm)
                            _rerun_fragment()
                    with hint_col:
                        with st.popover("💡 Support", use_container_width=True):
                            st.caption("Hints and chunk reveals stay hidden until you ask.")
                            next_index = len(st.session_state.current_sentence)
                            next_chunk = (
                                st.session_state.correct_words[next_index]
                                if next_index < len(st.session_state.correct_words)
                                else ""
                            )
                            if st.button(
                                "Give me a gentle hint",
                                use_container_width=True,
                                disabled=not next_chunk,
                            ):
                                with st.spinner("Preparing a small nudge…"):
                                    st.session_state.support_hint = generate_learning_hint(
                                        llm,
                                        st.session_state.goal_text,
                                        st.session_state.current_sentence,
                                        next_chunk,
                                        st.session_state.last_rejected_chunk,
                                    )
                                _rerun_fragment()
                            if st.button(
                                "Hide next chunk"
                                if st.session_state.show_ghost
                                else "Reveal next chunk",
                                use_container_width=True,
                                disabled=not next_chunk,
                            ):
                                st.session_state.show_ghost = not st.session_state.show_ghost
                                _rerun_fragment()
                    with finish_col:
                        is_complete = (
                            len(st.session_state.current_sentence)
                            >= len(st.session_state.correct_words)
                        )
                        if st.button(
                            "Finish ✓" if is_complete else "Check now ✓",
                            type="primary",
                            use_container_width=True,
                            disabled=not st.session_state.current_sentence,
                        ):
                            with st.spinner("Your AI teacher is reviewing…"):
                                st.session_state.feedback = generate_feedback(
                                    llm,
                                    st.session_state.goal_text,
                                    st.session_state.current_sentence,
                                    is_complete,
                                )
                            st.session_state.step = 2
                            st.rerun()

                with st.popover("＋ Add words manually", use_container_width=True):
                    with st.form("manual_input_form", clear_on_submit=True):
                        manual_word = st.text_input(
                            "Add words",
                            placeholder="Type one or more words",
                            label_visibility="collapsed",
                        )
                        submit_manual = st.form_submit_button("Add to sentence", use_container_width=True)
                    if submit_manual and manual_word.strip():
                        st.session_state.current_sentence.extend(manual_word.strip().split())
                        st.session_state.selection_feedback = ""
                        st.session_state.last_selected_chunk = manual_word.strip()
                        st.session_state.last_rejected_chunk = ""
                        st.session_state.support_hint = ""
                        st.session_state.show_ghost = False
                        with st.spinner("Adapting the puzzle to your sentence…"):
                            _replace_route(llm)
                        _rerun_fragment()


def render_completion_screen():
    is_complete = (
        len(st.session_state.current_sentence)
        >= len(st.session_state.correct_words)
    )
    target_lang = st.session_state.get("target_lang", "English (英語)")
    if is_complete:
        st.balloons()
    st.markdown(
        f"""
        <div class="wf-hero wf-complete-hero">
          <div class="wf-eyebrow">{"PUZZLE COMPLETE" if is_complete else "CHECKING YOUR PROGRESS"}</div>
          <h1>{"Nicely built." if is_complete else "Good progress."}</h1>
          <p>{"Here is what you created and what to notice next." if is_complete else "Review what you have built so far, then continue when you are ready."}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="result-card", border=True):
        st.markdown("<div class='wf-section-label'>YOUR GOAL</div>", unsafe_allow_html=True)
        st.write(st.session_state.goal_text)

        st.markdown("<div class='wf-section-label'>YOUR SENTENCE</div>", unsafe_allow_html=True)
        st.markdown(
            f"<div class='wf-final-sentence'>{html.escape(join_chunks(st.session_state.current_sentence, target_lang))}</div>",
            unsafe_allow_html=True,
        )

        st.markdown("<div class='wf-section-label'>TEACHER NOTES</div>", unsafe_allow_html=True)
        st.info(st.session_state.feedback)

    app_url = "https://wordflow-english.streamlit.app/"
    tweet_text = (
        "🧩 I completed a WordFlow puzzle!\n\n"
        if is_complete
        else "🧩 I am making progress on a WordFlow puzzle!\n\n"
    )
    tweet_text += (
        f"Goal: {st.session_state.goal_text}\n"
        f"Sentence: {join_chunks(st.session_state.current_sentence, target_lang)}\n\n"
        "#WordFlow"
    )
    share_url = (
        "https://twitter.com/intent/tweet?"
        f"text={urllib.parse.quote(tweet_text)}&url={urllib.parse.quote(app_url)}"
    )
    reset_col, share_col = st.columns(2, gap="small")
    with reset_col:
        if st.button(
            "Continue puzzle" if not is_complete else "Create another puzzle",
            type="primary",
            use_container_width=True,
        ):
            if not is_complete:
                st.session_state.step = 1
            else:
                reset_session_state()
                for key in [
                    "input_text_key",
                    "stt_goal",
                    "stt_goal_output",
                    "last_voice_text",
                    "random_preset",
                ]:
                    st.session_state.pop(key, None)
            st.rerun()
    with share_col:
        st.link_button("Share on X", share_url, use_container_width=True)
