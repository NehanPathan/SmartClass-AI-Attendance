import io

import segno
import streamlit as st

APP_URL = "https://smartclass-attendance.streamlit.app"


@st.dialog("Invite students")
def share_subject_dialog(subject_name, subject_code):
    join_url = f"{APP_URL}/?join-code={subject_code}"

    out = io.BytesIO()
    segno.make(join_url).save(out, kind="png", scale=10, border=2)

    st.markdown(f"Students can scan the code or open the link to join **{subject_name}**.")

    col1, col2 = st.columns([1, 1], vertical_alignment="center")
    with col1:
        st.image(out.getvalue(), width="stretch")
    with col2:
        st.caption("Invite link")
        st.code(join_url, language=None, wrap_lines=True)
        st.caption("Subject code")
        st.code(subject_code, language=None)
