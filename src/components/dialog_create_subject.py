import streamlit as st

from src.database.db import create_subject


@st.dialog("Create New Subject")
def create_subject_dialog(teacher_id):
    st.write("Enter the details of the new subject")

    sub_id = st.text_input("Subject Code", placeholder="CS101")
    sub_name = st.text_input("Subject Name", placeholder="Introduction to Computer Science")
    sub_section = st.text_input("Section", placeholder="A")

    if st.button("Create Subject Now", type="primary", key="create_subject_btn"):
        if sub_id.strip() and sub_name.strip() and sub_section.strip():
            try:
                create_subject(sub_id.strip().upper(), sub_name.strip(),
                               sub_section.strip(), teacher_id)
                st.toast("Subject created successfully!", icon="✅")
                st.rerun()
            except Exception as e:
                if "23505" in str(e) or "duplicate" in str(e).lower():
                    st.error("This subject code already exists. Please use a different code.")
                else:
                    st.error(f"Something went wrong: {e}")
        else:
            st.warning("Please fill in all the fields.")