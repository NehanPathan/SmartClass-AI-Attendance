import time

import numpy as np
import streamlit as st
from PIL import Image

from src.components.dialog_enroll import enroll_dialog
from src.components.footer import footer
from src.components.header import header
from src.components.subject_card import subject_card
from src.database.db import (
    create_student,
    get_all_students,
    get_student_attendance,
    get_student_subjects,
    unenroll_student_to_subject,
)
from src.pipelines.face_pipeline import get_face_embeddings, predict_attendance, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.ui.base_layout import page_title, style_base_layout


def logout():
    st.session_state["is_logged_in"] = False
    del st.session_state.student_data


def go_home():
    st.session_state["login_type"] = None
    st.query_params.clear()  # otherwise a ?join-code link would bounce back to this screen


def student_dashboard():
    student_data = st.session_state.student_data
    student_id = student_data["student_id"]
    header("Sign out", logout, user_name=student_data["name"], user_role="Student")

    c1, c2 = st.columns([3, 1], vertical_alignment="center")
    with c1:
        page_title(f"Hi, {student_data['name'].split()[0]}", "Your subjects and attendance at a glance.")
    with c2:
        if st.button("Join a subject", type="primary", icon=":material/add:", width="stretch"):
            enroll_dialog()

    with st.spinner("Loading your subjects..."):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}
    for log in logs:
        s = stats_map.setdefault(log["subject_id"], {"total": 0, "attended": 0})
        s["total"] += 1
        s["attended"] += bool(log.get("is_present"))

    total = sum(s["total"] for s in stats_map.values())
    attended = sum(s["attended"] for s in stats_map.values())
    m1, m2, m3 = st.columns(3)
    m1.metric("Subjects", len(subjects))
    m2.metric("Attended", f"{attended} / {total}")
    m3.metric("Rate", f"{attended / total:.0%}" if total else "—")

    st.space("small")
    if not subjects:
        st.info("You're not enrolled in any subjects yet. Ask your teacher for a subject code.", icon=":material/info:")
        return

    grid = st.container(key="grid_subjects")  # CSS grid in base_layout.py: 1-3 columns, reading order kept
    for sub_node in subjects:
        sub = sub_node["subjects"]
        sid = sub["subject_id"]
        stats = stats_map.get(sid, {"total": 0, "attended": 0})
        rate = f"{stats['attended'] / stats['total']:.0%}" if stats["total"] else "—"

        def unenroll_button(sid=sid, name=sub["name"]):
            if st.button("Leave subject", key=f"unenroll_{sid}", type="tertiary", icon=":material/logout:"):
                unenroll_student_to_subject(student_id, sid)
                st.toast(f"You left {name}")
                st.rerun()

        with grid:
            subject_card(
                name=sub["name"],
                code=sub["subject_code"],
                section=sub["section"],
                stats=[("Attended", stats["attended"]), ("Classes", stats["total"]), ("Rate", rate)],
                footer_callback=unenroll_button,
                key=sid,
            )


def student_screen():
    style_base_layout()

    if "student_data" in st.session_state:
        student_dashboard()
    else:
        student_login()

    footer()


def student_login():
    header("Back to home", go_home)

    _, col, _ = st.columns([1, 1.6, 1])
    with col:
        page_title("Sign in with Face ID", "Look at the camera and take a photo. New here? We'll set up your profile.", center=True)

        show_registration = False
        photo_source = st.camera_input("Face ID", label_visibility="collapsed")

        if photo_source:
            img = np.array(Image.open(photo_source))

            try:
                with st.spinner("Recognising..."):
                    detected, _, num_faces = predict_attendance(img)
                    students = get_all_students() if detected else []
            except Exception:
                st.error("We couldn't reach the attendance service. Check your connection and try again.")
                return

            if num_faces == 0:
                st.warning("No face detected. Make sure your face is well lit and centred.")
            elif num_faces > 1:
                st.warning("Multiple faces detected. Only you should be in frame.")
            elif detected:
                student_id = list(detected.keys())[0]
                student = next((s for s in students if s["student_id"] == student_id), None)
                if student:
                    st.session_state.is_logged_in = True
                    st.session_state.user_role = "student"
                    st.session_state.student_data = student
                    st.toast(f"Welcome back, {student['name']}")
                    time.sleep(0.5)
                    st.rerun()
            else:
                st.info("We don't recognise you yet — create your profile below.", icon=":material/person_add:")
                show_registration = True

        if show_registration:
            register_student(photo_source)


def register_student(photo_source):
    with st.container(border=True, key="card_register"):
        st.markdown("### Create your profile")
        new_name = st.text_input("Full name", placeholder="Nehan Pathan")

        st.markdown("**Voice profile** · optional")
        st.caption("Record a short phrase such as “I am present, my name is …” to enable voice attendance.")
        audio_data = st.audio_input("Voice sample", label_visibility="collapsed")

        if st.button("Create profile", type="primary", width="stretch"):
            if not new_name:
                st.warning("Please enter your name.")
                return
            with st.spinner("Creating profile..."):
                encodings = get_face_embeddings(np.array(Image.open(photo_source)))
                if not encodings:
                    st.error("Couldn't capture your facial features. Please retake the photo.")
                    return

                voice_emb = get_voice_embedding(audio_data.read()) if audio_data else None
                response_data = create_student(
                    new_name, face_embedding=encodings[0].tolist(), voice_embedding=voice_emb
                )

            if response_data:
                train_classifier()
                st.session_state.is_logged_in = True
                st.session_state.user_role = "student"
                st.session_state.student_data = response_data[0]
                st.toast(f"Profile created. Hi {new_name}!")
                time.sleep(0.5)
                st.rerun()
