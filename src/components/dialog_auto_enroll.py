import time

import streamlit as st

from src.database.db import enroll_student_to_subject

# Styles for this pop-up only
DIALOG_CSS = """
<style>
div[role="dialog"] { background: #ffffff !important; }
div[role="dialog"] h2 {
    font-family: inherit !important; font-size: 1.6rem !important;
    font-weight: 700 !important; line-height: 1.3 !important; color: #111 !important;
}
div[role="dialog"] button[aria-label="Close"] {
    background: #5865F2 !important; color: #fff !important;
    border-radius: 20px !important; width: 50px; height: 30px;
}
div[role="dialog"] button[aria-label="Close"] svg { fill: #fff; color: #fff; }
</style>
"""


def _wide_button(label, **kwargs):
    """Full-width button that works on old and new Streamlit versions."""
    try:
        return st.button(label, width="stretch", **kwargs)
    except TypeError:
        return st.button(label, use_container_width=True, **kwargs)


@st.dialog("Quick Enrollment")
def auto_enroll_dialog(student_id, subject):
    st.markdown(DIALOG_CSS, unsafe_allow_html=True)

    st.write(f"Would you like to enroll in **{subject['name']}**?")

    c1, c2 = st.columns(2, gap="large")

    # small pink "No thanks" on the left
    with c1:
        if st.button("No thanks", type="secondary", key="auto_enroll_no"):
            st.rerun()

    # wide blue "Yes enroll now!" on the right, success message right under it
    with c2:
        if _wide_button("Yes enroll now!", type="primary", key="auto_enroll_yes"):
            try:
                enroll_student_to_subject(student_id, subject['id'])
                st.success("Joined successfully!")
                time.sleep(1)
                st.rerun()
            except Exception as e:
                st.error(f"Something went wrong: {e}")