import streamlit as st

from src.components.header import brand_logo
from src.components.footer import footer_home
from src.components.subject_card import subject_card
from src.components.dialog_enroll import enroll_dialog
from src.components.dialog_auto_enroll import auto_enroll_dialog
from src.database.db import (
    get_subject_by_code,
    is_student_enrolled,
    get_student_subjects,
    get_student_attendance,
    unenroll_student_to_subject,
    update_student_voice,
)
from src.pipelines.voice_pipeline import (
    analyze_audio,
    get_voice_embedding,
    voice_packages_ready,
)


def wide_button(label, **kwargs):
    """A full-width button that works on old and new Streamlit versions."""
    try:
        return st.button(label, width="stretch", **kwargs)
    except TypeError:
        return st.button(label, use_container_width=True, **kwargs)


def student_id_of(student):
    # works with a 'student_id' column or the default 'id' column
    return student.get('student_id', student.get('id'))


def voice_section(student):
    if student.get('voice_embedding'):
        st.success("🎙️ Voice enrolled. You can be marked present by voice.")
        return

    st.caption(f'Tap the mic and say "I am present, my name is {student["name"]}" '
               "for 3-5 seconds, then tap stop.")

    ready, error = voice_packages_ready()
    if not ready:
        st.warning(f"Voice packages are not working, so your voice cannot be saved. Reason: {error}")

    audio = st.audio_input("Record your voice", key="dashboard_voice")

    if audio:
        duration, loudness = analyze_audio(audio.getvalue())

        if duration is not None:
            st.success(f"🎙️ Voice captured! Length: {duration:.1f} seconds")
            st.progress(loudness, text=f"Voice level: {loudness}%")

            if loudness < 5:
                st.warning("We could not hear anything. Please check your microphone and record again.")
            elif duration < 2:
                st.warning("Recording is too short. Please speak for at least 3 seconds.")

        if st.button("Save my voice", type="primary", key="save_voice_btn"):
            with st.spinner("Processing your voice..."):
                voice_emb = get_voice_embedding(audio.getvalue())

                if voice_emb is not None:
                    try:
                        update_student_voice(student, voice_emb)
                        st.session_state['student_data']['voice_embedding'] = voice_emb
                        st.session_state['student_toast'] = "Voice enrolled ✓"
                        st.rerun()
                    except Exception as e:
                        st.error(f"Something went wrong: {e}")


def student_dashboard():
    student_data = st.session_state['student_data']
    student_id = student_id_of(student_data)

    # pop-up shown once, right after login / registration
    toast_message = st.session_state.pop('student_toast', None)
    if toast_message:
        st.toast(toast_message, icon="👋")

    # opened from a share link / QR code -> ask if the student wants to join
    join_code = st.session_state.pop('join_code', None)
    if join_code:
        st.query_params.clear()

        try:
            link_subject = get_subject_by_code(join_code)
        except Exception as e:
            print(f"[join] could not read subject for code {join_code!r}: {e}")
            link_subject = None

        if not link_subject:
            print(f"[join] no subject found for code {join_code!r}")
            st.toast("This join link is not valid.", icon="⚠️")
        elif is_student_enrolled(student_id, link_subject['id']):
            print(f"[join] student {student_id} is already enrolled in {link_subject['name']!r}")
            st.toast(f"You are already enrolled in {link_subject['name']}.", icon="ℹ️")
        else:
            print(f"[join] opening Quick Enrollment for {link_subject['name']!r}")
            auto_enroll_dialog(student_id, link_subject)

    c1, c2 = st.columns(2, vertical_alignment='center', gap='large')

    with c1:
        brand_logo()

    with c2:
        st.subheader(f"Welcome, {student_data['name']}")
        if st.button("Logout", type='secondary', key='student_logout_btn',
                     icon=':material/logout:'):
            st.session_state['student_data'] = None
            st.session_state['is_logged_in'] = False
            st.session_state['user_role'] = None
            st.session_state['login_type'] = None
            st.toast("Logged out successfully.", icon="👋")
            st.rerun()

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2, vertical_alignment='center')

    with c1:
        st.header('Your Enrolled Subjects')

    with c2:
        if wide_button('Enroll in Subject', type='primary', key='open_enroll'):
            enroll_dialog(student_id)

    st.divider()

    try:
        with st.spinner('Loading your enrolled subjects..'):
            subjects = get_student_subjects(student_id)
            logs = get_student_attendance(student_id)
    except Exception as e:
        st.error(f"Could not load your subjects: {e}")
        subjects, logs = [], []

    # attendance numbers per subject
    stats_map = {}

    for log in logs:
        sid = log['subject_id']

        if sid not in stats_map:
            stats_map[sid] = {"total": 0, "attended": 0}

        stats_map[sid]['total'] += 1

        if log.get('is_present', True):
            stats_map[sid]['attended'] += 1

    if subjects:
        cols = st.columns(2)

        for i, sub in enumerate(subjects):
            sid = sub['id']
            stats = stats_map.get(sid, {"total": 0, "attended": 0})

            def unenroll_button(sub=sub, sid=sid):
                if wide_button("Unenroll from this course", type='tertiary',
                               icon=':material/delete_forever:', key=f"unenroll_{sid}"):
                    unenroll_student_to_subject(student_id, sid)
                    st.toast(f"Unenrolled from {sub['name']} successfully!")
                    st.rerun()

            with cols[i % 2]:
                subject_card(
                    name=sub['name'],
                    code=sub['subject_code'],
                    section=sub['section'],
                    stats=[
                        ('📅', 'Total', stats['total']),
                        ('✅', 'Attended', stats['attended']),
                    ],
                    footer_callback=unenroll_button,
                )
    else:
        st.info("You have not enrolled in any subject yet. Click 'Enroll in Subject' and enter the code from your teacher.")

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    with st.expander("🎙️ Voice enrollment", expanded=not student_data.get('voice_embedding')):
        voice_section(student_data)

    footer_home(color="#111")