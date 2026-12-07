import html

import streamlit as st

def render_translation_area():
    """任意表示のサポート内容を描画する"""
    st.markdown("<div class='wf-section-label'>SUPPORT</div>", unsafe_allow_html=True)
    if st.session_state.support_hint:
        st.caption("HINT")
        st.write(st.session_state.support_hint)
    if st.session_state.support_translation_visible and st.session_state.translation:
        st.caption("CURRENT MEANING")
        st.markdown(
            f"<div class='wf-translation'>{html.escape(st.session_state.translation)}</div>",
            unsafe_allow_html=True,
        )
    if not st.session_state.support_hint and not st.session_state.support_translation_visible:
        st.caption("Hints and meaning stay hidden until you open Support.")
