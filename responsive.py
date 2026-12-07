import streamlit as st


CSS = """
<style>
:root {
    --wf-bg: #f4f7fb;
    --wf-surface: #ffffff;
    --wf-text: #12233f;
    --wf-muted: #62718a;
    --wf-line: #dce4ef;
    --wf-primary: #2463eb;
    --wf-primary-dark: #174bc0;
    --wf-primary-soft: #eef4ff;
    --wf-shadow: 0 18px 48px rgba(30, 52, 90, 0.10);
}

*, *::before, *::after {
    box-sizing: border-box;
}

html {
    -webkit-text-size-adjust: 100%;
    text-size-adjust: 100%;
}

html, body, .stApp {
    max-width: 100%;
    overflow-x: hidden;
}

.stApp {
    color: var(--wf-text);
    background:
        radial-gradient(circle at 12% 0%, rgba(104, 150, 255, 0.13), transparent 30rem),
        radial-gradient(circle at 88% 4%, rgba(48, 194, 170, 0.10), transparent 26rem),
        var(--wf-bg) !important;
}

[data-testid="stMain"] {
    padding: 0 !important;
}

.stMainBlockContainer,
[data-testid="stMainBlockContainer"],
.block-container {
    width: 100% !important;
    max-width: 1080px !important;
    margin: 0 auto !important;
    padding: clamp(1rem, 3vw, 2.5rem) clamp(1rem, 4vw, 2rem) 5rem !important;
    padding-left: max(clamp(1rem, 4vw, 2rem), env(safe-area-inset-left)) !important;
    padding-right: max(clamp(1rem, 4vw, 2rem), env(safe-area-inset-right)) !important;
    padding-bottom: max(5rem, env(safe-area-inset-bottom)) !important;
}

[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stAppDeployButton"],
[data-testid="stHeader"],
#MainMenu,
footer {
    display: none !important;
}

[data-testid="stVerticalBlock"] {
    gap: 0.75rem;
}

[data-testid="stColumn"],
[data-testid="column"] {
    min-width: 0 !important;
}

[data-testid="stButton"] button,
[data-testid="stFormSubmitButton"] button,
[data-testid="stPopover"] button {
    min-width: 0 !important;
    min-height: 46px;
    border-radius: 12px !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    white-space: normal !important;
    overflow-wrap: anywhere !important;
}

[data-testid="stButton"] button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"],
[data-testid="stBaseButton-primaryFormSubmit"] {
    border-color: var(--wf-primary) !important;
    background: var(--wf-primary) !important;
    color: white !important;
    box-shadow: 0 5px 0 var(--wf-primary-dark);
}

[data-testid="stButton"] button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] button[kind="primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover {
    border-color: var(--wf-primary-dark) !important;
    background: var(--wf-primary-dark) !important;
}

[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input {
    border-radius: 12px !important;
    color: var(--wf-text) !important;
    font-size: 16px !important;
}

[data-testid="stSelectbox"] > div,
[data-testid="stSelectbox"] div[data-baseweb="select"] {
    min-width: 0 !important;
}

[data-testid="stAlert"] {
    border-radius: 14px;
}

.wf-hero {
    width: min(100%, 760px);
    margin: 0 auto clamp(1.5rem, 4vw, 2.5rem);
    text-align: center;
}

.wf-eyebrow,
.wf-progress-label,
.wf-section-label {
    color: var(--wf-primary);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.11em;
    line-height: 1.2;
}

.wf-hero h1 {
    margin: 0.25rem 0 0.5rem !important;
    color: var(--wf-text);
    font-size: clamp(2.2rem, 7vw, 4rem) !important;
    line-height: 1.02 !important;
    letter-spacing: -0.055em;
}

.wf-hero p {
    max-width: 620px;
    margin: 0 auto;
    color: var(--wf-muted);
    font-size: clamp(1rem, 2.2vw, 1.15rem);
}

.wf-complete-hero {
    margin-bottom: 1.5rem;
}

.st-key-setup-card,
.st-key-result-card {
    width: min(100%, 760px);
    margin: 0 auto;
    padding: clamp(1rem, 3vw, 1.75rem);
    border: 1px solid rgba(203, 214, 230, 0.9);
    border-radius: 24px;
    background: rgba(255, 255, 255, 0.96);
    box-shadow: var(--wf-shadow);
}

.wf-section-label {
    margin-bottom: 0.65rem;
}

.wf-lang-arrow {
    display: flex;
    min-height: 100%;
    align-items: flex-end;
    justify-content: center;
    padding-bottom: 0.65rem;
    color: var(--wf-primary);
    font-size: 1.35rem;
    font-weight: 800;
}

.st-key-setup-card [data-testid="stForm"] {
    border: 0;
    padding: 0;
}

.st-key-workspace-header {
    margin-bottom: 0.4rem;
}

.st-key-workspace-header [data-testid="stButton"] {
    display: flex;
    justify-content: flex-end;
}

.st-key-workspace-header [data-testid="stButton"] button {
    width: min(100%, 170px) !important;
}

.wf-progress-label {
    padding-top: 0.85rem;
    color: var(--wf-muted);
}

.st-key-workspace-header [data-testid="stProgress"] {
    margin-top: -0.35rem;
}

.st-key-workspace-header [data-testid="stProgress"] > div {
    height: 5px;
}

.st-key-goal-panel,
.st-key-translation-panel,
.st-key-puzzle-card {
    height: 100%;
    padding: 1.15rem;
    border: 1px solid var(--wf-line);
    border-radius: 20px;
    background: var(--wf-surface);
    box-shadow: 0 12px 32px rgba(30, 52, 90, 0.07);
}

.st-key-translation-panel {
    margin-top: 0.85rem;
    background: var(--wf-primary-soft);
}

.wf-goal {
    color: var(--wf-text);
    font-size: 1rem;
    font-weight: 700;
    line-height: 1.6;
    max-height: 11rem;
    padding-right: 0.25rem;
    overflow-y: auto;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

.wf-translation {
    color: #294c79;
    font-size: 0.96rem;
    line-height: 1.6;
    overflow-wrap: anywhere;
}

.wf-sentence {
    min-height: 118px;
    max-height: 260px;
    overflow-y: auto;
    padding: 1.2rem;
    border: 2px solid var(--wf-line);
    border-radius: 16px;
    background: #f9fbfe;
    font-size: clamp(1.35rem, 3.4vw, 2rem);
    line-height: 1.45;
    overflow-wrap: anywhere;
}

.wf-step-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    margin: -0.25rem 0 0.6rem;
    padding: 0.35rem 0.65rem;
    border: 1px solid #b8d8cd;
    border-radius: 999px;
    color: #256b55;
    background: #eef9f5;
    font-size: 0.78rem;
    animation: wf-step-in 320ms ease-out;
}

.wf-step-badge strong {
    color: #165442;
}

.wf-sentence-current {
    color: var(--wf-text);
    font-weight: 800;
}

.wf-sentence-ghost {
    color: #95a3b7;
    font-style: italic;
}

.wf-choose-label {
    margin-top: 1.2rem;
}

.wf-selection-feedback {
    margin: 0.9rem 0 0;
    padding: 0.7rem 0.85rem;
    border: 1px solid #c9d8f6;
    border-radius: 10px;
    color: #4e4a88;
    background: #f5f3ff;
    font-size: 0.88rem;
    font-weight: 700;
}

.st-key-candidates {
    margin: 0.25rem 0 1rem;
    animation: wf-candidates-in 220ms ease-out;
}

.st-key-candidates [data-testid="stButton"] button {
    min-height: 52px;
    border: 1px solid #cbd8ea !important;
    background: #fff;
    color: var(--wf-text);
    box-shadow: 0 3px 0 #d9e2ef;
}

.st-key-candidates [data-testid="stButton"] button:hover {
    border-color: var(--wf-primary) !important;
    color: var(--wf-primary);
    transform: translateY(-1px);
}

.st-key-actions {
    margin-top: 0.5rem;
    padding-top: 1rem;
    border-top: 1px solid var(--wf-line);
}

.wf-final-sentence {
    padding: 0.35rem 0 1.35rem;
    color: var(--wf-primary);
    font-size: clamp(1.65rem, 4vw, 2.4rem);
    font-weight: 800;
    line-height: 1.35;
    overflow-wrap: anywhere;
}

div[data-baseweb="popover"],
[data-testid="stPopoverBody"] {
    width: min(92vw, 560px) !important;
    max-width: min(92vw, 560px) !important;
}

img, video, canvas, svg, table, pre,
[data-testid="stCustomComponentV1"],
[data-testid="stCustomComponentV1"] > div,
[data-testid="stCustomComponentV1"] iframe,
[data-testid="stIFrame"],
iframe {
    max-width: 100% !important;
}

@media (max-width: 760px) {
    .stMainBlockContainer,
    [data-testid="stMainBlockContainer"],
    .block-container {
        max-width: 760px !important;
        padding: 1rem 1rem 4.5rem !important;
    }

    .wf-hero {
        margin-bottom: 1.25rem;
    }

    .wf-hero h1 {
        font-size: clamp(2.25rem, 12vw, 3.1rem) !important;
    }

    .wf-hero p {
        max-width: 92%;
        font-size: 1rem;
    }

    .st-key-setup-card {
        padding: 1rem;
        border-radius: 18px;
    }

    .st-key-puzzle-layout
        > [data-testid="stLayoutWrapper"]
        > [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap: 0.85rem !important;
    }

    .st-key-puzzle-layout
        > [data-testid="stLayoutWrapper"]
        > [data-testid="stHorizontalBlock"]
        > [data-testid="stColumn"] {
        width: 100% !important;
        max-width: 100% !important;
        flex: 1 1 100% !important;
    }

    .st-key-goal-panel,
    .st-key-translation-panel,
    .st-key-puzzle-card {
        padding: 1rem;
        border-radius: 16px;
    }

    .wf-sentence {
        min-height: 104px;
        padding: 1rem;
    }
}

@media (min-width: 761px) and (max-width: 860px) {
    .st-key-puzzle-layout
        > [data-testid="stLayoutWrapper"]
        > [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap: 0.85rem !important;
    }

    .st-key-puzzle-layout
        > [data-testid="stLayoutWrapper"]
        > [data-testid="stHorizontalBlock"]
        > [data-testid="stColumn"] {
        width: 100% !important;
        max-width: 100% !important;
        flex: 1 1 100% !important;
    }
}

@media (max-width: 640px) {
    .stApp {
        background: var(--wf-bg) !important;
    }

    .stMainBlockContainer,
    [data-testid="stMainBlockContainer"],
    .block-container {
        min-height: 100dvh !important;
        padding-left: max(0.75rem, env(safe-area-inset-left)) !important;
        padding-right: max(0.75rem, env(safe-area-inset-right)) !important;
    }

    .wf-lang-arrow {
        align-items: center;
        padding: 1.4rem 0 0;
    }

    .st-key-workspace-header [data-testid="stButton"] button {
        min-height: 40px;
        font-size: 0.78rem !important;
    }

    .wf-progress-label {
        font-size: 0.66rem;
        letter-spacing: 0.08em;
    }

    .st-key-goal-panel,
    .st-key-translation-panel {
        box-shadow: none;
    }

    .st-key-candidates [data-testid="stButton"] button {
        min-height: 50px;
        padding: 0.6rem 0.45rem;
        font-size: 0.92rem !important;
    }

    .st-key-actions [data-testid="stButton"] button {
        min-height: 48px;
        padding-inline: 0.3rem;
        font-size: 0.8rem !important;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        scroll-behavior: auto !important;
        transition: none !important;
        animation: none !important;
    }
}

@keyframes wf-step-in {
    from { opacity: 0; transform: translateY(5px) scale(0.97); }
    to { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes wf-candidates-in {
    from { opacity: 0.45; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
}
</style>
"""


def inject_responsive_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def container_with_key(key: str, **kwargs):
    try:
        return st.container(key=key, **kwargs)
    except TypeError:
        return st.container(**kwargs)


def columns_nowrap(n: int, **kwargs):
    try:
        return st.columns(n, wrap=False, **kwargs)
    except TypeError:
        return st.columns(n, **kwargs)
