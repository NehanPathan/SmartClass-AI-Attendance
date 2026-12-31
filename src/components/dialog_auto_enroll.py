import time

import streamlit as st

from src.database.config import supabase
from src.database.db import enroll_student_to_subject


def _close():
    st.query_params.clear()
    st.rerun()


@st.dialog("Join subject")
def auto_enroll_dialog(subject_code):
    student_id = st.session_state.student_data["student_id"]

    res = (
        supabase.table("subjects")
        .select("subject_id, name")
        .eq("subject_code", subject_code)
        .execute()
    )
    if not res.data:
        st.error("This invite link is invalid or the subject no longer exists.")
        if st.button("Close", width="stretch"):
            _close()
        return
    subject = res.data[0]

    check = (
        supabase.table("subject_students")
        .select("*")
        .eq("subject_id", subject["subject_id"])
        .eq("student_id", student_id)
        .execute()
    )
    if check.data:
        st.info(f"You're already enrolled in **{subject['name']}**.")
        if st.button("Got it", width="stretch"):
            _close()
        return

    st.markdown(f"You've been invited to join **{subject['name']}**.")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Not now", width="stretch"):
            _close()
    with col2:
        if st.button("Join subject", type="primary", width="stretch"):
            enroll_student_to_subject(student_id, subject["subject_id"])
            st.success("Joined successfully")
            st.query_params.clear()
            time.sleep(1)
            st.rerun()
