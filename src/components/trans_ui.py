import html

import streamlit as st

def render_translation_area():
    """途中翻訳と任意表示のヒントを描画する"""
    st.markdown("<div class='wf-section-label'>SUPPORT</div>", unsafe_allow_html=True)
    st.caption("CURRENT MEANING")
    st.markdown(
        f"<div class='wf-translation'>{html.escape(st.session_state.translation)}</div>",
        unsafe_allow_html=True,
    )
    if st.session_state.support_hint:
        st.caption("HINT")
        st.write(st.session_state.support_hint)
