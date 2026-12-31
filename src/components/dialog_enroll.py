import time

import streamlit as st

from src.database.config import supabase
from src.database.db import enroll_student_to_subject


@st.dialog("Join a subject")
def enroll_dialog():
    st.caption("Enter the subject code your teacher shared with you.")
    join_code = st.text_input("Subject code", placeholder="CS101")

    if st.button("Join subject", type="primary", width="stretch"):
        if not join_code:
            st.warning("Please enter a subject code.")
            return
        res = (
            supabase.table("subjects")
            .select("subject_id, name, subject_code")
            .eq("subject_code", join_code)
            .execute()
        )
        if not res.data:
            st.error("No subject found with that code.")
            return
        subject = res.data[0]
        student_id = st.session_state.student_data["student_id"]

        check = (
            supabase.table("subject_students")
            .select("*")
            .eq("subject_id", subject["subject_id"])
            .eq("student_id", student_id)
            .execute()
        )
        if check.data:
            st.info("You're already enrolled in this subject.")
        else:
            enroll_student_to_subject(student_id, subject["subject_id"])
            st.success(f"Joined {subject['name']}")
            time.sleep(1)
            st.rerun()
