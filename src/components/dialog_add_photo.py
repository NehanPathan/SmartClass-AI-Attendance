import streamlit as st
from PIL import Image


@st.dialog("Add classroom photos")
def add_photos_dialog():
    st.caption("Capture or upload one or more photos of the class. Every recognised face is marked present.")

    source = st.segmented_control(
        "Source",
        options=["camera", "upload"],
        format_func={"camera": ":material/photo_camera: Camera", "upload": ":material/upload: Upload"}.get,
        default="camera",
        required=True,
        label_visibility="collapsed",
        key="photo_tab",
    )

    if source == "camera":
        cam_photo = st.camera_input("Take a photo", key="dialog_cam", label_visibility="collapsed")
        if cam_photo:
            st.session_state.attendance_images.append(Image.open(cam_photo))
            st.toast("Photo added")
            st.rerun()

    else:
        uploaded_files = st.file_uploader(
            "Upload images",
            type=["jpg", "png", "jpeg"],
            accept_multiple_files=True,
            key="dialog_upload",
            label_visibility="collapsed",
        )
        if uploaded_files:
            for f in uploaded_files:
                st.session_state.attendance_images.append(Image.open(f))
            st.toast(f"{len(uploaded_files)} photo(s) added")
            st.rerun()

    if st.button("Done", type="primary", width="stretch"):
        st.rerun()
