
import streamlit as st
from PIL import Image
import hashlib


@st.dialog("Click or Upload photos")
def add_photo_dialog():

    st.write("Add classroom photos to scan for attendance")

    # Initialize session state
    if 'attendance_image' not in st.session_state:
        st.session_state.attendance_image = []

    if 'processed_photos' not in st.session_state:
        st.session_state.processed_photos = set()

    if 'photo_tab' not in st.session_state:
        st.session_state.photo_tab = 'camera'

    # Camera and Upload buttons
    t1, t2 = st.columns(2)

    with t1:
        type1 = "primary" if st.session_state.photo_tab == 'camera' else 'tertiary'

        if st.button("Camera", type=type1, width='stretch'):
            st.session_state.photo_tab = 'camera'

    with t2:
        type2 = "primary" if st.session_state.photo_tab == 'upload' else 'tertiary'

        if st.button("Upload Photos", type=type2, width='stretch'):
            st.session_state.photo_tab = 'upload'

    # Camera section
    if st.session_state.photo_tab == 'camera':

        cam_photo = st.camera_input("Click Photo", key='dialog_cam')

        if cam_photo:
            photo_bytes = cam_photo.getvalue()
            photo_hash = hashlib.sha256(photo_bytes).hexdigest()

            if photo_hash not in st.session_state.processed_photos:

                st.session_state.attendance_image.append(
                    Image.open(cam_photo).copy()
                )

                st.session_state.processed_photos.add(photo_hash)
                st.toast("Photo Captured")

    # Upload section
    if st.session_state.photo_tab == 'upload':

        uploaded_photos = st.file_uploader(
            "Choose image files",
            type=['jpeg', 'jpg', 'png'],
            accept_multiple_files=True,
            key='upload_dialog'
        )

        if uploaded_photos:

            for f in uploaded_photos:

                photo_bytes = f.getvalue()
                photo_hash = hashlib.sha256(photo_bytes).hexdigest()

                if photo_hash not in st.session_state.processed_photos:

                    st.session_state.attendance_image.append(
                        Image.open(f).copy()
                    )

                    st.session_state.processed_photos.add(photo_hash)
                    st.toast("Photo Uploaded Successfully!")

    st.divider()

    # Done button
    if st.button("Done", type='primary', width='stretch'):
        st.rerun()
