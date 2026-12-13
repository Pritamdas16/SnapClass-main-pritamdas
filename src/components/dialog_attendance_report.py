import pandas as pd
import streamlit as st

from src.database.db import create_attendance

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

RESULT_KEYS = ('attendance_roster', 'attendance_sources', 'show_report', 'voice_results')


def _wide_button(label, **kwargs):
    try:
        return st.button(label, width="stretch", **kwargs)
    except TypeError:
        return st.button(label, use_container_width=True, **kwargs)


def clear_attendance_result():
    for key in RESULT_KEYS:
        st.session_state.pop(key, None)


def merged_sources():
    """Photo results + voice results together: {student_id: ['Photo 1', 'Voice']}"""
    sources = {
        sid: [l for l in labels if l != 'Voice']
        for sid, labels in st.session_state.get('attendance_sources', {}).items()
    }

    for sid in st.session_state.get('voice_results', {}):
        sources.setdefault(sid, []).append('Voice')

    return sources


def render_attendance_report(roster, subject_id, prefix):
    """Review table + Discard / Confirm & Save buttons (used inside pop-ups)."""
    sources = merged_sources()

    st.write("Please review attendance before confirming.")

    rows = []
    for s in roster:
        labels = sources.get(s['student_id'])
        rows.append({
            "Name": s['name'],
            "ID": s['student_id'],
            "Source": ", ".join(labels) if labels else "-",
            "Status": "✅ Present" if labels else "❌ Absent",
        })

    st.dataframe(pd.DataFrame(rows), hide_index=True)

    c1, c2 = st.columns(2)

    with c1:
        if _wide_button('Discard', type='secondary', key=f'{prefix}_discard_btn'):
            clear_attendance_result()
            st.rerun()

    with c2:
        if _wide_button('Confirm & Save', type='primary', key=f'{prefix}_confirm_btn'):
            log_rows = [
                {
                    "subject_id": subject_id,
                    "student_id": s['student_id'],
                    "is_present": bool(sources.get(s['student_id'])),
                }
                for s in roster
            ]

            try:
                create_attendance(log_rows)
            except Exception as e:
                st.error(f"Could not save attendance: {e}")
                return

            clear_attendance_result()
            st.session_state.attendance_images = []
            st.toast("Attendance saved successfully!", icon="✅")
            st.rerun()


@st.dialog("Attendance Reports")
def attendance_report_dialog():
    st.markdown(DIALOG_CSS, unsafe_allow_html=True)

    roster = st.session_state.get('attendance_roster', [])
    subject_id = st.session_state.get('attendance_for')

    render_attendance_report(roster, subject_id, prefix="report")