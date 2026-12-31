import streamlit as st

from src.database.db import create_attendance


def show_attendance_result(df, logs):
    present = int((df["Status"] == "Present").sum())
    m1, m2, m3 = st.columns(3)
    m1.metric("Present", present)
    m2.metric("Absent", len(df) - present)
    m3.metric("Enrolled", len(df))

    st.caption("Review the results before saving.")
    st.dataframe(
        df.style.map(
            lambda v: "color: #16A34A; font-weight: 600" if v == "Present" else "color: #DC2626",
            subset=["Status"],
        ),
        hide_index=True,
        width="stretch",
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Discard", width="stretch"):
            st.session_state.voice_attendance_results = None
            st.session_state.attendance_images = []
            st.rerun()

    with col2:
        if st.button("Save attendance", width="stretch", type="primary"):
            try:
                create_attendance(logs)
                st.toast("Attendance saved")
                st.session_state.attendance_images = []
                st.session_state.voice_attendance_results = None
                st.rerun()
            except Exception:
                st.error("Couldn't save attendance. Please try again.")


@st.dialog("Attendance results", width="large")
def attendance_result_dialog(df, logs):
    show_attendance_result(df, logs)
