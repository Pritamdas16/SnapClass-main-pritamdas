import io

import numpy as np
import streamlit as st
from PIL import Image

from src.ui.base_layout import apply_base_style
from src.components.header import header_dashboard
from src.components.footer import footer_home
from src.screens.student_dashboard import student_dashboard
from src.database.db import get_all_students, create_student, get_subject_by_code
from src.pipelines.face_pipeline import (
    get_face_embeddings,
    predict_attendance,
    train_classifier,
    get_match_distances,
)
from src.pipelines.voice_pipeline import (
    get_voice_embedding,
    voice_packages_ready,
    analyze_audio,
)


def photo_to_np(photo):
    return np.array(Image.open(io.BytesIO(photo.getvalue())).convert("RGB"))


def login_student(student, message):
    st.session_state['is_logged_in'] = True
    st.session_state['user_role'] = 'student'
    st.session_state['student_data'] = student
    st.session_state['student_toast'] = message
    st.rerun()


def student_screen():
    apply_base_style()

    if st.session_state.get('student_data'):
        student_dashboard()
        return

    header_dashboard()

    st.markdown('<div class="page-title">Login with FaceID</div>',
                unsafe_allow_html=True)

    # opened from a share link / QR code -> tell the student what happens next
    pending_code = st.session_state.get('join_code')
    if pending_code:
        try:
            pending_subject = get_subject_by_code(pending_code)
        except Exception:
            pending_subject = None

        if pending_subject:
            st.info(f"You are joining **{pending_subject['name']}**. "
                    "Scan your face to continue.")
        else:
            st.warning("This join link is not valid, but you can still log in.")

    show_registration = False

    photo_source = st.camera_input("Position your face in the center",
                                   key="student_camera")

    if photo_source:
        img = photo_to_np(photo_source)

        with st.spinner('AI is scanning..'):
            detected, all_ids, num_faces = predict_attendance(img)

            if num_faces == 0:
                st.warning('Face not found! Please try again in better light.')
            elif num_faces > 1:
                st.warning('Multiple faces found. Only one person should be in the photo.')
            else:
                if detected:
                    student_id = list(detected.keys())[0]
                    all_students = get_all_students()
                    student = next(
                        (s for s in all_students
                         if s.get('student_id', s.get('id')) == student_id),
                        None,
                    )

                    if student:
                        login_student(student, f"Welcome back, {student['name']}!")

                st.info('Face not recognized! You might be a new student!')
                show_registration = True

                # DEBUG (remove later): how far is this face from each registered student
                for sid, dist in get_match_distances(img):
                    st.caption(f"[debug] student id {sid}: distance {dist:.2f} (must be 0.60 or less)")

    if show_registration:
        with st.container(border=True):
            st.header('Register new Profile')
            new_name = st.text_input("Enter your name", placeholder='E.g. Pritam Das')

            st.subheader('Optional : Voice Enrollment')
            st.info("Enroll your voice for voice-only attendance")

            voice_ready, voice_error = voice_packages_ready()
            if not voice_ready:
                st.warning("Voice packages are not working on this computer, so your voice "
                           f"will NOT be saved. Reason: {voice_error}")

            audio_data = None

            try:
                audio_data = st.audio_input(
                    'Record a short phrase like "I am present, my name is Pritam."'
                )
            except Exception:
                st.error('Audio Data failed!')

            st.caption("Tap the mic, speak for 3-5 seconds, then tap stop. "
                       "You will see the sound wave moving while it records.")

            if audio_data:
                duration, loudness = analyze_audio(audio_data.getvalue())

                if duration is not None:
                    st.success(f"🎙️ Voice captured! Length: {duration:.1f} seconds")
                    st.progress(loudness, text=f"Voice level: {loudness}%")

                    if loudness < 5:
                        st.warning("We could not hear anything. Please check your microphone and record again.")
                    elif duration < 2:
                        st.warning("Recording is too short. Please speak for at least 3 seconds.")
                else:
                    st.success("🎙️ Voice captured!")

            if st.button('Create Account', type='primary', key="create_account_btn"):
                if new_name.strip():
                    with st.spinner('Creating profile and processing your voice..'):
                        encodings = get_face_embeddings(img)

                        if encodings:
                            face_emb = encodings[0].tolist()

                            voice_emb = None
                            if audio_data:
                                voice_emb = get_voice_embedding(audio_data.getvalue())

                                if voice_emb is None:
                                    st.error("Your voice could not be processed, so the account was "
                                             "not created. Fix the error above, or delete the "
                                             "recording to continue without voice.")
                                    st.stop()

                            try:
                                response_data = create_student(
                                    new_name.strip(),
                                    face_embedding=face_emb,
                                    voice_embedding=voice_emb,
                                )
                            except Exception as e:
                                st.error(f"Something went wrong: {e}")
                                response_data = None

                            if response_data:
                                train_classifier()
                                voice_note = " Voice enrolled ✓" if voice_emb else " (no voice saved)"
                                login_student(response_data[0],
                                              f"Profile created! Hi {new_name.strip()}!{voice_note}")
                        else:
                            st.error("Couldn't capture your facial features for registration.")
                else:
                    st.warning('Please enter your name!')

    footer_home(color="#111")