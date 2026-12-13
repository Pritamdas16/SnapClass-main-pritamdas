import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Dela+Gothic+One&display=swap');

header[data-testid="stHeader"], footer { display: none; }
.block-container { padding-top: 2rem; max-width: 720px; }

/* headings */
.page-title {
    font-family: 'Dela Gothic One', sans-serif;
    font-size: 34px; color: #111; text-align: center; margin: 10px 0 30px 0;
}
.brand { display:flex; align-items:center; gap:12px; }
.brand-logo {
    width:90px; height:90px; background:#FFFC00; border:4px solid #000;
    border-radius:22px; display:flex; align-items:center; justify-content:center;
    font-size:50px;
}
.brand-name {
    font-family:'Dela Gothic One', sans-serif; font-size:44px;
    line-height:0.9; color:#5865F2; letter-spacing:1px;
    -webkit-text-stroke: 2px #5865F2;      /* extra bold */
    text-shadow: 3px 3px 0 #3b45c4;
}

/* labels (Enter username, Enter name ...) */
div[data-testid="stTextInput"] label p {
    color: #111 !important;
    font-weight: 600;
}

/* input box */
div[data-baseweb="input"], div[data-baseweb="base-input"] {
    background: #eef0fb !important;
    border: 1px solid #c9ccf2 !important;
    border-radius: 8px;
}

/* typed text ar placeholder */
div[data-testid="stTextInput"] input {
    background: #eef0fb !important;
    color: #111 !important;
    caret-color: #111;
}
div[data-testid="stTextInput"] input::placeholder {
    color: #7a7f9a !important;
    opacity: 1;
}

/* password eye button */
div[data-testid="stTextInput"] button {
    background: #5865F2 !important;
    color: #fff !important;
    border-radius: 50%;
}
div[data-testid="stTextInput"] button svg { fill: #fff; color: #fff; }

/* buttons (all) */
div.stButton > button {
    border-radius: 30px; padding: 10px 22px; border: none;
    color: #fff; font-weight: 700; width: 100%;
}
/* blue = primary */
div.stButton > button[kind="primary"] { background:#5865F2; }
div.stButton > button[kind="primary"]:hover { background:#3b45c4; color:#fff; }
/* pink = secondary */
div.stButton > button[kind="secondary"] { background:#ec4899; }
div.stButton > button[kind="secondary"]:hover { background:#be2f78; color:#fff; }

/* camera */
div[data-testid="stCameraInput"] label p { color:#111 !important; font-weight:600; }
div[data-testid="stCameraInput"] button {
    background:#5865F2 !important; color:#fff !important;
    border-radius:30px; border:none; font-weight:700;
}
/* audio recorder */
div[data-testid="stAudioInput"] label p { color:#111 !important; font-weight:600; }
div[data-testid="stAudioInput"] > div { background:#eef0fb !important; border-radius:12px; }
div[data-testid="stAudioInput"] button {
    background:#5865F2 !important; color:#fff !important;
    border-radius:50%; border:none;
}
div[data-testid="stAudioInput"] button svg { fill:#fff; color:#fff; }

/* register box + headings inside it */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px; border: 1px solid #c9ccf2;
}
div[data-testid="stVerticalBlockBorderWrapper"] h2 {
    font-family: 'Dela Gothic One', sans-serif; color:#111; font-size:34px;
}
div[data-testid="stVerticalBlockBorderWrapper"] h3 { color:#111; }
/* dark pill = inactive tab */
div.stButton > button[kind="tertiary"] { background:#111; color:#fff; }
div.stButton > button[kind="tertiary"]:hover { background:#333; color:#fff; }
/* page headings (Manage Subjects, Take AI Attendance ...) */
h2 {
    font-family: 'Dela Gothic One', sans-serif !important;
    color: #111 !important; font-size: 34px !important; line-height: 1.05 !important;
}

/* share-code button keeps its own width (not full width) */
div[class*="st-key-share_"] button { width: auto !important; }
/* ---- pop-up dialogs ---- */
div[role="dialog"] { background: #fff !important; }
div[role="dialog"] h2 {
    font-family: inherit !important; font-size: 1.6rem !important;
    font-weight: 700 !important; line-height: 1.3 !important;
}
.dialog-heading {
    font-family: 'Dela Gothic One', sans-serif;
    font-size: 36px; line-height: 1.05; color: #1b1b2f; margin: 18px 0 14px 0;
}
div[role="dialog"] button[aria-label="Close"] {
    background: #5865F2 !important; color: #fff !important;
    border-radius: 20px !important; width: 50px; height: 30px;
}
div[role="dialog"] button[aria-label="Close"] svg { fill: #fff; color: #fff; }
div[role="dialog"] h3 { color: #1b1b2f !important; }
</style>
"""


def style_base_layout():
    """Shared styles (fonts, inputs, buttons ...) without any page background."""
    st.markdown(CSS, unsafe_allow_html=True)


def style_background_dashboard():
    """Light lavender background (login / register / dashboard pages)."""
    st.markdown("<style>.stApp { background: #dfe1fb; }</style>", unsafe_allow_html=True)


HOME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Dela+Gothic+One&display=swap');

.stApp { background: #5865F2; }
.block-container { max-width: 900px !important; padding-top: 3rem !important; }

/* hide the little link icon next to headings */
[data-testid="stHeaderActionElements"] { display: none !important; }

/* SNAP CLASS title */
h1 {
    font-family: 'Dela Gothic One', sans-serif !important;
    color: #fff !important; text-align: center;
    font-size: 72px !important; line-height: 0.95 !important;
    text-shadow: 4px 4px 0 #3b45c4;
    padding: 10px 0 40px 0 !important;
}

/* Student / Teacher cards = every column that holds a button */
div[data-testid="stColumn"]:has(button) {
    background: #dfe1fb;
    border-radius: 60px;
    padding: 40px 34px;
}
div[data-testid="stColumn"]:has(button) h2,
div[data-testid="stColumn"]:has(button) h3 {
    font-family: 'Dela Gothic One', sans-serif !important;
    color: #111 !important; font-size: 34px !important; line-height: 1.05;
}
div[data-testid="stColumn"]:has(button) button {
    background: #5865F2 !important; color: #fff !important;
    border: none; border-radius: 30px; font-weight: 700; width: auto;
    padding: 8px 22px;
}
div[data-testid="stColumn"]:has(button) button:hover {
    background: #3b45c4 !important; color: #fff !important;
}
</style>
"""


def style_background_home():
    """Blue background + card/title styling (home page)."""
    st.markdown(HOME_CSS, unsafe_allow_html=True)


def apply_base_style():
    """Shared styles + lavender background (used by teacher/student screens)."""
    style_base_layout()
    style_background_dashboard()