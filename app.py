# -*- coding: utf-8 -*-
import sys
import logging
import streamlit as st

st.set_page_config(
    page_title="WordFlow English",
    page_icon="🧩",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ★ レイアウト用CSSはここに集約（中身は responsive.py）。この2行が唯一の追加点。
from responsive import inject_responsive_css

inject_responsive_css()

from src.state_manager import init_session_state
from src.llm_engine import load_model
from src.components import goal_ui, puzzle_ui

if sys.platform == "win32":
    logging.getLogger("asyncio").setLevel(logging.CRITICAL)
    logging.getLogger("tornado.application").setLevel(logging.CRITICAL)

init_session_state()
llm = load_model()

if st.session_state.step == 0:
    goal_ui.render_input_form(llm)

elif st.session_state.step == 1:
    puzzle_ui.render_puzzle_area(llm)

elif st.session_state.step == 2:
    puzzle_ui.render_completion_screen()
