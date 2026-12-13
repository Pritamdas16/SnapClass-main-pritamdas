import io

import streamlit as st
from PIL import Image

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


def _to_image(file):
    image = Image.open(io.BytesIO(file.getvalue())).convert("RGB")
    image.load()
    return image


@st.dialog("Capture or upload photos")
def add_photos_dialog():
    st.markdown(DIALOG_CSS, unsafe_allow_html=True)

    st.write('Add classroom photos to scan for attendance')

    if 'attendance_images' not in st.session_state:
        st.session_state.attendance_images = []

    if 'photo_tab' not in st.session_state:
        st.session_state.photo_tab = 'camera'

    t1, t2 = st.columns(2)

    with t1:
        type_camera = "primary" if st.session_state.photo_tab == 'camera' else 'tertiary'
        if _wide_button('Camera', type=type_camera, key='photo_tab_camera'):
            st.session_state.photo_tab = 'camera'
            try:
                st.rerun(scope="fragment")
            except TypeError:
                pass

    with t2:
        type_upload = "primary" if st.session_state.photo_tab == 'upload' else 'tertiary'
        if _wide_button('Upload photos', type=type_upload, key='photo_tab_upload'):
            st.session_state.photo_tab = 'upload'
            try:
                st.rerun(scope="fragment")
            except TypeError:
                pass

    if st.session_state.photo_tab == 'camera':
        cam_photo = st.camera_input('Take Snapshot', key='dialog_cam')
        if cam_photo:
            st.session_state.attendance_images.append(_to_image(cam_photo))
            st.toast('Photo Captured')
            st.rerun()

    if st.session_state.photo_tab == 'upload':
        uploaded_files = st.file_uploader(
            'Choose image files',
            type=['jpg', 'png', 'jpeg'],
            accept_multiple_files=True,
            key='dialog_upload',
        )

        if uploaded_files:
            for f in uploaded_files:
                st.session_state.attendance_images.append(_to_image(f))

            st.toast('Photo Uploaded Successfully')
            st.rerun()

    st.divider()

    if _wide_button('Done', type='primary', key='photos_done_btn'):
        st.rerun()