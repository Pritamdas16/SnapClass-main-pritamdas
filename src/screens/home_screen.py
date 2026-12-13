import streamlit as st

from src.components.footer import footer_home

# Put your own logo link here if you want to use an image instead of the drawn logo
LOGO_URL = ""

STUDENT_IMG = "https://i.ibb.co/844D9Lrt/mascot-student.png"
TEACHER_IMG = "https://i.ibb.co/CsmQQV6X/mascot-prof.png"

LOGO_SVG = """
<svg width="112" height="96" viewBox="0 0 110 110" xmlns="http://www.w3.org/2000/svg">
  <rect x="3" y="3" width="104" height="104" rx="26" fill="#FFF200" stroke="#000" stroke-width="3"/>
  <path d="M27 94 C27 73 40 67 55 67 C70 67 83 73 83 94 Z" fill="#fff" stroke="#000" stroke-width="2.5" stroke-linejoin="round"/>
  <ellipse cx="55" cy="51" rx="12" ry="14" fill="#fff" stroke="#000" stroke-width="2.5"/>
  <path d="M43 40 L43 48 Q55 55 67 48 L67 40 Z" fill="#fff" stroke="#000" stroke-width="2.5" stroke-linejoin="round"/>
  <polygon points="28,36 55,25 82,36 55,47" fill="#fff" stroke="#000" stroke-width="2.5" stroke-linejoin="round"/>
  <line x1="80" y1="37" x2="80" y2="50" stroke="#000" stroke-width="2.5" stroke-linecap="round"/>
</svg>
"""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Outfit:wght@500;700&display=swap');

.stApp { background: #5865F2; }
header[data-testid="stHeader"], footer { display: none; }
[data-testid="stHeaderActionElements"] { display: none !important; }
.block-container { max-width: 600px !important; padding-top: 2.5rem !important; }

.logo { display: flex; justify-content: center; }
.title {
    font-family: 'Dela Gothic One', sans-serif;
    font-size: 54px; line-height: 0.95; text-align: center;
    color: #e3e5ff; text-shadow: 2px 3px 0 #aab0f5;
    margin: 12px 0 32px 0; letter-spacing: 1px;
}

/* cards */
.st-key-student_card, .st-key-teacher_card {
    background: #dfe1fb; border-radius: 32px;
    padding: 20px 22px; min-height: 235px;
}
.card-title {
    font-family: 'Dela Gothic One', sans-serif;
    font-size: 20px; line-height: 1.05; color: #1b1b2f; margin-bottom: 6px;
}

/* portal buttons */
.st-key-student_card button, .st-key-teacher_card button {
    width: auto; background: #5865F2; color: #fff; border: none;
    border-radius: 30px; padding: 2px 14px; font-size: 14px;
    font-family: 'Outfit', sans-serif; font-weight: 700;
}
.st-key-student_card button:hover, .st-key-teacher_card button:hover {
    background: #3b45c4; color: #fff;
}
</style>
"""


def home_screen():
    st.markdown(CSS, unsafe_allow_html=True)

    # logo
    if LOGO_URL:
        st.markdown(f'<div class="logo"><img src="{LOGO_URL}" height="96"></div>',
                    unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="logo">{LOGO_SVG}</div>', unsafe_allow_html=True)

    st.markdown('<div class="title">SNAP<br>CLASS</div>', unsafe_allow_html=True)

    col_student, col_teacher = st.columns(2, gap="medium")

    with col_student:
        with st.container(key="student_card"):
            st.markdown('<div class="card-title">I\'m<br>Student</div>',
                        unsafe_allow_html=True)
            st.image(STUDENT_IMG, width=80)
            if st.button("Student Portal ↗", key="btn_student"):
                st.session_state['login_type'] = 'student'
                st.rerun()

    with col_teacher:
        with st.container(key="teacher_card"):
            st.markdown('<div class="card-title">I\'m<br>Teacher</div>',
                        unsafe_allow_html=True)
            st.image(TEACHER_IMG, width=80)
            if st.button("Teacher Portal ↗", key="btn_teacher"):
                st.session_state['login_type'] = 'teacher'
                st.rerun()

    footer_home(color="white")