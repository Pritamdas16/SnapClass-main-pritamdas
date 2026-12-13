import streamlit as st

from src.components.dialog_attendance_report import render_attendance_report
from src.pipelines.voice_pipeline import (
    analyze_audio,
    process_bulk_audio,
    voice_packages_ready,
)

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
    try:
        return st.button(label, width="stretch", **kwargs)
    except TypeError:
        return st.button(label, use_container_width=True, **kwargs)


@st.dialog("Voice Attendance")
def voice_attendance_dialog(roster_students):
    st.markdown(DIALOG_CSS, unsafe_allow_html=True)

    # only students who enrolled their voice can be recognised
    candidates = {
        s['student_id']: s['voice_embedding']
        for s in roster_students
        if s.get('voice_embedding')
    }

    if not candidates:
        st.warning("None of the students in this subject have enrolled their voice yet. "
                   "Students can enroll their voice from their dashboard.")
        return

    ready, error = voice_packages_ready()
    if not ready:
        st.error(f"Voice packages are not working, so voice attendance is not available. Reason: {error}")
        return

    st.write("Record audio of students saying I am present. Then AI will recognize the students")

    # the red sound wave moves up and down while you speak
    audio = st.audio_input("Record classroom audio", key="voice_attendance_audio")

    if audio:
        duration, loudness = analyze_audio(audio.getvalue())

        if duration is not None:
            st.caption(f"🎙️ Audio captured: {duration:.1f} seconds, voice level {loudness}%")

            if loudness < 5:
                st.warning("We could not hear anything. Please check your microphone and record again.")

    if _wide_button("Analyze Audio", type="primary", key="analyze_voice_btn"):
        if not audio:
            st.warning("Please record the classroom audio first.")
        else:
            with st.spinner("AI is listening.."):
                st.session_state['voice_results'] = process_bulk_audio(audio.getvalue(), candidates)

    # the review table appears right here, under the recorder
    if 'voice_results' in st.session_state:
        st.divider()

        if not st.session_state['voice_results']:
            st.warning("No enrolled voice was recognised. Please try again, closer to the microphone.")

        roster = [{'student_id': s['student_id'], 'name': s['name']} for s in roster_students]
        render_attendance_report(roster, st.session_state.get('attendance_for'), prefix="voice")