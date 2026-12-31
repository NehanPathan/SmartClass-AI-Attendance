import time
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st

from src.components.dialog_add_photo import add_photos_dialog
from src.components.dialog_attendance_results import attendance_result_dialog
from src.components.dialog_create_subject import create_subject_dialog
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_voice_attendance import voice_attendance_dialog
from src.components.footer import footer
from src.components.header import header
from src.components.subject_card import subject_card
from src.database.config import supabase
from src.database.db import (
    check_teacher_exists,
    create_teacher,
    get_attendance_for_teacher,
    get_teacher_subjects,
    teacher_login,
)
from src.pipelines.face_pipeline import predict_attendance
from src.ui.base_layout import page_title, style_base_layout

TABS = {
    "take_attendance": ":material/photo_camera: Take attendance",
    "manage_subjects": ":material/menu_book: Subjects",
    "attendance_records": ":material/history: Records",
}


def go_home():
    st.session_state["login_type"] = None


def teacher_screen():
    style_base_layout()

    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif st.session_state.get("teacher_login_type", "login") == "login":
        teacher_screen_login()
    else:
        teacher_screen_register()

    footer()


def logout():
    st.session_state["is_logged_in"] = False
    del st.session_state.teacher_data


def teacher_dashboard():
    teacher_data = st.session_state.teacher_data
    teacher_id = teacher_data["teacher_id"]
    header("Sign out", logout, user_name=teacher_data["name"], user_role="Teacher")

    page_title(
        f"Welcome back, {teacher_data['name'].split()[0]}",
        "Take attendance, manage subjects and review past sessions.",
    )

    subjects = get_teacher_subjects(teacher_id)

    m1, m2, m3 = st.columns(3)
    m1.metric("Subjects", len(subjects))
    m2.metric("Students", sum(s["total_students"] for s in subjects))
    m3.metric("Sessions", sum(s["total_classes"] for s in subjects))

    st.space("small")
    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = "take_attendance"
    st.segmented_control(
        "Section",
        options=list(TABS),
        format_func=TABS.get,
        key="current_teacher_tab",
        required=True,
        label_visibility="collapsed",
    )
    st.space("small")

    tab = st.session_state.current_teacher_tab
    if tab == "take_attendance":
        teacher_tab_take_attendance(subjects)
    elif tab == "manage_subjects":
        teacher_tab_manage_subjects(teacher_id, subjects)
    else:
        teacher_tab_attendance_records(teacher_id)


def teacher_tab_take_attendance(subjects):
    if "attendance_images" not in st.session_state:
        st.session_state.attendance_images = []

    if not subjects:
        st.info("Create your first subject in the **Subjects** tab to start taking attendance.", icon=":material/info:")
        return

    subject_options = {f"{s['name']} · {s['subject_code']}": s["subject_id"] for s in subjects}

    with st.container(border=True, key="card_session"):
        st.markdown("### New attendance session")
        st.caption("Pick a subject, then add classroom photos or record the class saying “present”.")
        selected_subject_label = st.selectbox("Subject", options=list(subject_options.keys()))
        col2, col3 = st.columns(2)
        with col2:
            if st.button("Add photos", icon=":material/add_a_photo:", width="stretch"):
                add_photos_dialog()
        with col3:
            if st.button("Voice attendance", icon=":material/mic:", width="stretch"):
                voice_attendance_dialog(subject_options[selected_subject_label])

        selected_subject_id = subject_options[selected_subject_label]
        images = st.session_state.attendance_images

        if images:
            st.divider()
            st.markdown(f"**Photos** · {len(images)} added")
            gallery_cols = st.columns(4)
            for idx, img in enumerate(images):
                with gallery_cols[idx % 4]:
                    st.image(img, width="stretch", caption=f"Photo {idx + 1}")

            with st.container(horizontal=True, horizontal_alignment="right"):
                if st.button("Clear photos", type="tertiary", icon=":material/delete:"):
                    st.session_state.attendance_images = []
                    st.rerun()
                if st.button("Run face analysis", type="primary", icon=":material/auto_awesome:"):
                    run_face_analysis(images, selected_subject_id)


def run_face_analysis(images, selected_subject_id):
    with st.spinner("Scanning classroom photos..."):
        all_detected_ids = {}
        for idx, img in enumerate(images):
            detected, _, _ = predict_attendance(np.array(img.convert("RGB")))
            for sid in detected or {}:
                all_detected_ids.setdefault(int(sid), []).append(f"Photo {idx + 1}")

        enrolled_students = (
            supabase.table("subject_students")
            .select("*, students(*)")
            .eq("subject_id", selected_subject_id)
            .execute()
        ).data

    if not enrolled_students:
        st.warning("No students are enrolled in this subject yet.")
        return

    results, attendance_to_log = [], []
    current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    for node in enrolled_students:
        student = node["students"]
        sources = all_detected_ids.get(int(student["student_id"]), [])
        is_present = len(sources) > 0
        results.append(
            {
                "Name": student["name"],
                "ID": student["student_id"],
                "Detected in": ", ".join(sources) if is_present else "—",
                "Status": "Present" if is_present else "Absent",
            }
        )
        attendance_to_log.append(
            {
                "student_id": student["student_id"],
                "subject_id": selected_subject_id,
                "timestamp": current_timestamp,
                "is_present": is_present,
            }
        )

    attendance_result_dialog(pd.DataFrame(results), attendance_to_log)


def teacher_tab_manage_subjects(teacher_id, subjects):
    # Horizontal container keeps title + button on one row on phones.
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.markdown("### Your subjects", width="content")
        if st.button("New subject", type="primary", icon=":material/add:"):
            create_subject_dialog(teacher_id)

    if not subjects:
        st.info("No subjects yet. Create one to start inviting students.", icon=":material/info:")
        return

    grid = st.container(key="grid_subjects")  # CSS grid in base_layout.py: 1-3 columns, reading order kept
    for sub in subjects:

        def share_btn(sub=sub):
            if st.button(
                "Share invite",
                key=f"share_{sub['subject_code']}",
                icon=":material/qr_code_2:",
                width="stretch",
            ):
                share_subject_dialog(sub["name"], sub["subject_code"])

        with grid:
            subject_card(
                name=sub["name"],
                code=sub["subject_code"],
                section=sub["section"],
                stats=[("Students", sub["total_students"]), ("Sessions", sub["total_classes"])],
                footer_callback=share_btn,
                key=sub["subject_id"],
            )


def teacher_tab_attendance_records(teacher_id):
    st.markdown("### Session history")
    records = get_attendance_for_teacher(teacher_id)

    if not records:
        st.info("No attendance sessions recorded yet.", icon=":material/info:")
        return

    df = pd.DataFrame(
        {
            "ts_group": r["timestamp"].split(".")[0] if r.get("timestamp") else None,
            "Date": datetime.fromisoformat(r["timestamp"]) if r.get("timestamp") else None,
            "Subject": r["subjects"]["name"],
            "Code": r["subjects"]["subject_code"],
            "is_present": bool(r.get("is_present", False)),
        }
        for r in records
    )

    summary = (
        df.groupby(["ts_group", "Date", "Subject", "Code"])
        .agg(Present=("is_present", "sum"), Total=("is_present", "count"))
        .reset_index()
        .sort_values(by="ts_group", ascending=False)
    )
    summary["Attendance"] = summary["Present"] / summary["Total"] * 100

    st.dataframe(
        summary[["Date", "Subject", "Code", "Present", "Total", "Attendance"]],
        width="stretch",
        hide_index=True,
        column_config={
            "Date": st.column_config.DatetimeColumn(format="D MMM YYYY, h:mm a"),
            "Attendance": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100),
        },
    )


def login_teacher(username, password):
    if not username or not password:
        return False

    teacher = teacher_login(username, password)

    if teacher:
        st.session_state.user_role = "teacher"
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True
        return True

    return False


def auth_column():
    """Narrow centred column for sign-in / sign-up forms."""
    return st.columns([1, 1.3, 1])[1]


def teacher_screen_login():
    header("Back to home", go_home)
    with auth_column():
        page_title("Sign in", "Access your teacher workspace.", center=True)
        with st.form("teacher_login", border=True):
            teacher_username = st.text_input("Username", placeholder="ananyaroy")
            teacher_pass = st.text_input("Password", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Sign in", type="primary", width="stretch")

        if submitted:
            try:
                if login_teacher(teacher_username, teacher_pass):
                    st.toast("Signed in")
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
            except Exception:
                st.error("We couldn't reach the sign-in service. Check your connection and try again.")

        with st.container(horizontal=True, horizontal_alignment="center", vertical_alignment="center"):
            st.caption("New to SmartClass?", width="content")
            if st.button("Create an account", type="tertiary"):
                st.session_state.teacher_login_type = "register"
                st.rerun()


def register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm):
    if not teacher_username or not teacher_name or not teacher_pass:
        return False, "All fields are required."
    if teacher_pass != teacher_pass_confirm:
        return False, "Passwords don't match."

    try:
        if check_teacher_exists(teacher_username):
            return False, "That username is already taken."
        create_teacher(teacher_username, teacher_pass, teacher_name)
        return True, "Account created. You can sign in now."
    except Exception:
        return False, "Something went wrong. Please try again."


def teacher_screen_register():
    header("Back to home", go_home)
    with auth_column():
        page_title("Create your account", "Set up a teacher workspace in under a minute.", center=True)
        with st.form("teacher_register", border=True):
            teacher_name = st.text_input("Full name", placeholder="Ananya Roy")
            teacher_username = st.text_input("Username", placeholder="ananyaroy")
            teacher_pass = st.text_input("Password", type="password", placeholder="••••••••")
            teacher_pass_confirm = st.text_input("Confirm password", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Create account", type="primary", width="stretch")

        if submitted:
            success, message = register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm)
            if success:
                st.success(message)
                time.sleep(1.5)
                st.session_state.teacher_login_type = "login"
                st.rerun()
            else:
                st.error(message)

        with st.container(horizontal=True, horizontal_alignment="center", vertical_alignment="center"):
            st.caption("Already have an account?", width="content")
            if st.button("Sign in", type="tertiary"):
                st.session_state.teacher_login_type = "login"
                st.rerun()
