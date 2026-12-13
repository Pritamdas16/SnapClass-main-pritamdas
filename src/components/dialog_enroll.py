import streamlit as st

from src.database.db import (
    get_subject_by_code,
    is_student_enrolled,
    enroll_student_to_subject,
)


@st.dialog("Enroll in Subject")
def enroll_dialog(student_id):
    st.write("Enter the subject code provided by your teacher to enroll")
    join_code = st.text_input("Subject Code", placeholder="Eg. CS101")

    if st.button("Enroll now", type="primary", key="enroll_now_btn"):
        if join_code.strip():
            try:
                subject = get_subject_by_code(join_code)

                if not subject:
                    st.error("No subject found with this code. Please check and try again.")
                elif is_student_enrolled(student_id, subject['id']):
                    st.warning("You are already enrolled in this subject.")
                else:
                    enroll_student_to_subject(student_id, subject['id'])
                    st.toast(f"Successfully enrolled in {subject['name']}!", icon="✅")
                    st.rerun()
            except Exception as e:
                st.error(f"Something went wrong: {e}")
        else:
            st.warning("Please enter a subject code.")
