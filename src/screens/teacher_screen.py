import streamlit as st

from src.ui.base_layout import apply_base_style
from src.components.header import header_dashboard
from src.components.footer import footer_home
from src.screens.teacher_dashboard import teacher_dashboard
from src.database.db import check_teacher_exists, create_teacher, teacher_login


def register_form():
    st.markdown('<div class="page-title">Register your teacher profile</div>',
                unsafe_allow_html=True)

    username = st.text_input("Enter username", placeholder="@pritam")
    name = st.text_input("Enter name", placeholder="Pritam Das")
    password = st.text_input("Enter password", type="password",
                             placeholder="Enter your password")
    confirm = st.text_input("Confirm password", type="password",
                            placeholder="Confirm your password")

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Register Now", type="primary",
                     icon=":material/person_add:", key="register_btn"):
            username, name = username.strip(), name.strip()

            if not (username and name and password and confirm):
                st.error("Please fill in all the fields.")
            elif len(password) < 6:
                st.error("Password must be at least 6 characters long.")
            elif password != confirm:
                st.error("Passwords do not match.")
            elif check_teacher_exists(username):
                st.error("This username is already taken. Please choose another one.")
            else:
                try:
                    create_teacher(username, password, name)
                    st.success("Registration successful! You can now log in.")
                except Exception as e:
                    st.error(f"Something went wrong: {e}")

    with col2:
        if st.button("Login instead", type="secondary",
                     icon=":material/login:", key="to_login_btn"):
            st.session_state['teacher_mode'] = 'login'
            st.rerun()


def login_form():
    st.markdown('<div class="page-title">Login as a teacher</div>',
                unsafe_allow_html=True)

    username = st.text_input("Enter username", placeholder="@pritam")
    password = st.text_input("Enter password", type="password",
                             placeholder="Enter your password")

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Login", type="primary",
                     icon=":material/login:", key="login_btn"):
            username = username.strip()

            if not (username and password):
                st.error("Please enter both username and password.")
            else:
                try:
                    teacher = teacher_login(username, password)
                except Exception as e:
                    st.error(f"Something went wrong: {e}")
                else:
                    if teacher:
                        st.session_state['teacher_data'] = teacher
                        st.session_state['show_welcome_toast'] = True
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

    with col2:
        if st.button("Register instead", type="secondary",
                     icon=":material/person_add:", key="to_register_btn"):
            st.session_state['teacher_mode'] = 'register'
            st.rerun()


def teacher_screen():
    apply_base_style()

    # already logged in -> show the dashboard
    if st.session_state.get('teacher_data'):
        teacher_dashboard()
        return

    header_dashboard()

    if 'teacher_mode' not in st.session_state:
        st.session_state['teacher_mode'] = 'register'

    if st.session_state['teacher_mode'] == 'register':
        register_form()
    else:
        login_form()

    footer_home(color="#111")