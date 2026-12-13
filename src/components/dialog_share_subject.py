import io

import segno
import streamlit as st

# Styles for this pop-up only
DIALOG_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Dela+Gothic+One&display=swap');

div[role="dialog"] {
    background: #ffffff !important;
    width: 640px !important;
    max-width: 94vw !important;
}
div[role="dialog"] h2 {
    font-family: inherit !important; font-size: 1.6rem !important;
    font-weight: 700 !important; line-height: 1.3 !important; color: #111 !important;
}
.dialog-heading {
    font-family: 'Dela Gothic One', sans-serif;
    font-size: 34px; line-height: 1.05; color: #1b1b2f; margin: 14px 0 12px 0;
}
div[role="dialog"] h3 { color: #1b1b2f !important; }
div[role="dialog"] button[aria-label="Close"] {
    background: #5865F2 !important; color: #fff !important;
    border-radius: 20px !important; width: 50px; height: 30px;
}
div[role="dialog"] button[aria-label="Close"] svg { fill: #fff; color: #fff; }
</style>
"""


@st.dialog("Share Class Link")
def share_subject_dialog(subject_name, subject_code):
    st.markdown(DIALOG_CSS, unsafe_allow_html=True)

    # Your deployed app address. While deploying, type this same name in the
    # "App URL" box:  snapclass-pritamdas  (if it is taken, choose another name
    # and change it here too).
    # For testing on your own computer, set it to "" (empty) to use localhost.
    app_domain = "https://snapclass-pritamdas.streamlit.app"

    if not app_domain:
        try:
            app_domain = st.context.url
        except Exception:
            app_domain = "http://localhost:8501"

    app_domain = str(app_domain).split("?")[0].rstrip("/")

    join_url = f"{app_domain}/?join-code={subject_code}"

    st.markdown('<div class="dialog-heading">Scan to Join</div>', unsafe_allow_html=True)

    qr = segno.make(join_url)

    out = io.BytesIO()

    qr.save(out, kind='png', scale=10, border=1)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('### Copy Link')
        st.code(join_url, language="text")
        st.code(subject_code, language="text")
        st.info("Copy this link to share on Whatsapp or Email")

    with col2:
        st.markdown('### Scan to Join')
        st.image(out.getvalue(), caption="QRCODE for class joining")