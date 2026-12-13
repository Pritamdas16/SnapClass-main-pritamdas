from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st

from src.components.header import brand_logo
from src.components.footer import footer_home
from src.components.subject_card import subject_card
from src.components.dialog_create_subject import create_subject_dialog
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_add_photo import add_photos_dialog
from src.components.dialog_voice_attendance import voice_attendance_dialog
from src.components.dialog_attendance_report import attendance_report_dialog
from src.pipelines.face_pipeline import predict_attendance
from src.database.db import (
    get_teacher_subjects,
    get_subject_students,
    create_attendance,
    get_teacher_attendance,
)


def teacher_id_of(teacher):
    # works with a 'teacher_id' column or the default 'id' column
    return teacher.get('teacher_id', teacher.get('id'))


def teacher_dashboard():
    teacher_data = st.session_state['teacher_data']

    # pop-up shown once, right after login
    if st.session_state.pop('show_welcome_toast', False):
        st.toast("Welcome back!", icon="👋")

    c1, c2 = st.columns(2, vertical_alignment='center', gap='large')

    with c1:
        brand_logo()

    with c2:
        st.subheader(f"Welcome, {teacher_data['name']}")
        if st.button("Logout", type='secondary', key='teacher_logout_btn',
                     icon=':material/logout:'):
            st.session_state['teacher_data'] = None
            st.session_state['is_logged_in'] = False
            st.session_state['user_role'] = None
            st.session_state['login_type'] = None
            st.session_state.pop('current_teacher_tab', None)
            st.toast("Logged out successfully.", icon="👋")
            st.rerun()

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = 'take_attendance'

    tab1, tab2, tab3 = st.columns(3)

    with tab1:
        type1 = "primary" if st.session_state.current_teacher_tab == 'take_attendance' else "tertiary"
        if st.button('Take Attendance', type=type1, icon=':material/ar_on_you:', key='tab_attendance'):
            st.session_state.current_teacher_tab = 'take_attendance'
            st.rerun()

    with tab2:
        type2 = "primary" if st.session_state.current_teacher_tab == 'manage_subjects' else "tertiary"
        if st.button('Manage Subjects', type=type2, icon=':material/book_ribbon:', key='tab_subjects'):
            st.session_state.current_teacher_tab = 'manage_subjects'
            st.rerun()

    with tab3:
        type3 = "primary" if st.session_state.current_teacher_tab == 'attendance_records' else "tertiary"
        if st.button('Attendance Records', type=type3, icon=':material/cards_stack:', key='tab_records'):
            st.session_state.current_teacher_tab = 'attendance_records'
            st.rerun()

    st.divider()

    if st.session_state.current_teacher_tab == "take_attendance":
        teacher_tab_take_attendance()
    if st.session_state.current_teacher_tab == "manage_subjects":
        teacher_tab_manage_subjects()
    if st.session_state.current_teacher_tab == "attendance_records":
        teacher_tab_attendance_records()

    footer_home(color="#111")


def wide_button(label, **kwargs):
    """A full-width button that works on old and new Streamlit versions."""
    try:
        return st.button(label, width="stretch", **kwargs)
    except TypeError:
        return st.button(label, use_container_width=True, **kwargs)


def reset_attendance_result():
    for key in ('attendance_roster', 'attendance_sources', 'show_report', 'voice_results'):
        st.session_state.pop(key, None)


def run_face_analysis(subject_id):
    images = st.session_state.attendance_images

    if not images:
        st.warning("Please add at least one photo first.")
        return

    try:
        roster = get_subject_students(subject_id)
    except Exception as e:
        st.error(f"Could not load the students of this subject: {e}")
        return

    if not roster:
        st.warning("No students are enrolled in this subject yet.")
        return

    enrolled_ids = {s['student_id'] for s in roster}
    sources = {}

    with st.spinner('AI is scanning the photos..'):
        for number, img in enumerate(images, start=1):
            detected, all_ids, num_faces = predict_attendance(np.array(img.convert("RGB")))

            for sid in detected.keys():
                if sid in enrolled_ids:
                    sources.setdefault(sid, []).append(f"Photo {number}")

    # keep students already marked by voice
    for sid, labels in st.session_state.get('attendance_sources', {}).items():
        if 'Voice' in labels and sid in enrolled_ids:
            sources.setdefault(sid, []).append('Voice')

    st.session_state['attendance_roster'] = [
        {'student_id': s['student_id'], 'name': s['name']} for s in roster
    ]
    st.session_state['attendance_sources'] = sources
    st.session_state['show_report'] = True


def teacher_tab_take_attendance():
    teacher_id = teacher_id_of(st.session_state['teacher_data'])

    st.header('Take AI Attendance')

    if 'attendance_images' not in st.session_state:
        st.session_state.attendance_images = []

    try:
        subjects = get_teacher_subjects(teacher_id)
    except Exception as e:
        st.error(f"Could not load subjects: {e}")
        return

    if not subjects:
        st.warning("You have no subjects yet. Create one in the Manage Subjects tab first.")
        return

    c1, c2 = st.columns([3, 1], vertical_alignment='bottom')

    with c1:
        subject_index = st.selectbox(
            "Select Subject",
            options=list(range(len(subjects))),
            format_func=lambda i: f"{subjects[i]['name']} - {subjects[i]['subject_code']}",
            key="attendance_subject_index",
        )

    with c2:
        if wide_button('Add Photos', type='primary', icon=':material/photo_library:',
                       key='add_photos_btn'):
            add_photos_dialog()

    subject = subjects[subject_index]
    subject_id = subject['id']

    # another subject selected -> forget the old result
    if st.session_state.get('attendance_for') != subject_id:
        reset_attendance_result()
        st.session_state['attendance_for'] = subject_id

    st.divider()

    images = st.session_state.attendance_images

    if images:
        st.header('Added Photos')
        st.image(images, caption=[f"Photo {i + 1}" for i in range(len(images))], width=170)
    else:
        st.caption("No photos added yet. Click 'Add Photos' to take or upload classroom photos.")

    b1, b2, b3 = st.columns(3)

    with b1:
        if wide_button('Clear all photos', type='tertiary', icon=':material/delete:',
                       key='clear_photos_btn'):
            st.session_state.attendance_images = []
            reset_attendance_result()
            st.toast("All photos cleared")
            st.rerun()

    with b2:
        if wide_button('Run Face Analysis', type='secondary', icon=':material/analytics:',
                       key='run_face_btn'):
            run_face_analysis(subject_id)

    with b3:
        if wide_button('Use Voice Attendance', type='primary', icon=':material/mic:',
                       key='voice_att_btn'):
            try:
                roster_students = get_subject_students(subject_id)
            except Exception as e:
                roster_students = []
                st.error(f"Could not load the students of this subject: {e}")

            if roster_students:
                st.session_state.pop('voice_results', None)
                voice_attendance_dialog(roster_students)
            else:
                st.warning("No students are enrolled in this subject yet.")

    # face / voice analysis finished -> show the report pop-up
    if st.session_state.pop('show_report', False):
        attendance_report_dialog()


def teacher_tab_manage_subjects():
    teacher_id = teacher_id_of(st.session_state['teacher_data'])

    col1, col2 = st.columns(2, vertical_alignment='center')

    with col1:
        st.header('Manage Subjects')

    with col2:
        if st.button('Create New Subject', type='secondary', key='open_create_subject'):
            create_subject_dialog(teacher_id)

    # list all subjects
    try:
        subjects = get_teacher_subjects(teacher_id)
    except Exception as e:
        st.error(f"Could not load subjects: {e}")
        return

    if subjects:
        for sub in subjects:
            stats = [
                ("👥", "Students", sub['total_students']),
                ("⏰", "Classes", sub['total_classes']),
            ]

            def share_btn(sub=sub):
                if st.button(f"Share Code: {sub['name']}",
                             key=f"share_{sub['subject_code']}",
                             icon=":material/share:"):
                    share_subject_dialog(sub['name'], sub['subject_code'])
                st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

            subject_card(
                name=sub['name'],
                code=sub['subject_code'],
                section=sub['section'],
                stats=stats,
                footer_callback=share_btn,
            )
    else:
        st.info("No subjects yet. Click 'Create New Subject' to add your first one.")


def teacher_tab_attendance_records():
    teacher_id = teacher_id_of(st.session_state['teacher_data'])

    st.header('Attendance Records')

    try:
        records = get_teacher_attendance(teacher_id)
    except Exception as e:
        st.error(f"Could not load attendance records: {e}")
        return

    if not records:
        st.info("No attendance has been taken yet. Take attendance first and it will appear here.")
        return

    data = []

    for r in records:
        ts = r.get('timestamp')

        try:
            time_text = datetime.fromisoformat(str(ts)).astimezone().strftime("%Y-%m-%d %I:%M %p")
        except Exception:
            time_text = "N/A"

        data.append({
            # rows saved together share the same second -> one class
            "ts_group": str(ts).split(".")[0] if ts else None,
            "Time": time_text,
            "Subject": r['subject'],
            "Subject Code": r['subject_code'],
            "is_present": r['is_present'],
        })

    df = pd.DataFrame(data)

    summary = (
        df.groupby(['ts_group', 'Time', 'Subject', 'Subject Code'], dropna=False)
        .agg(
            Present_Count=('is_present', 'sum'),
            Total_Count=('is_present', 'count'),
        )
        .reset_index()
    )

    summary['Attendance Stats'] = (
        "✅ " + summary['Present_Count'].astype(int).astype(str) + " /"
        + summary['Total_Count'].astype(str) + " Students"
    )

    display_df = (
        summary.sort_values(by='ts_group', ascending=False)
        [['Time', 'Subject', 'Subject Code', 'Attendance Stats']]
    )

    st.dataframe(display_df, hide_index=True)