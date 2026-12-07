import html

import streamlit as st

def render_translation_area():
    """現在組み立てている文のリアルタイム翻訳を描画する"""
    st.markdown("<div class='wf-section-label'>CURRENT MEANING</div>", unsafe_allow_html=True)
    if st.session_state.translation:
        st.markdown(
            f"<div class='wf-translation'>{html.escape(st.session_state.translation)}</div>",
            unsafe_allow_html=True,
        )
    else:
        st.caption("Translation will appear after the next choice.")
