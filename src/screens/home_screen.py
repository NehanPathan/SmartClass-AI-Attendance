import streamlit as st

from src.components.footer import footer
from src.components.header import header
from src.ui.base_layout import style_base_layout

ROLES = [
    {
        "key": "teacher",
        "icon": ":material/co_present:",
        "title": "Teacher workspace",
        "text": "Create subjects, invite students and take attendance from a single classroom photo or voice recording.",
        "points": ["Face & voice attendance", "QR code class invites", "Session history and reports"],
        "cta": "Continue as teacher",
    },
    {
        "key": "student",
        "icon": ":material/face:",
        "title": "Student portal",
        "text": "Sign in with Face ID — no passwords. Join classes with a code and track your attendance.",
        "points": ["Passwordless Face ID sign-in", "Optional voice profile", "Per-subject attendance stats"],
        "cta": "Continue as student",
    },
]


def home_screen():
    style_base_layout()
    header()

    st.html(
        """
        <div class="sc-hero">
            <span class="sc-pill"><span class="sc-dot"></span>Face &amp; voice recognition</span>
            <h1>Attendance in seconds,<br/><span>not minutes.</span></h1>
            <p>SmartClass recognises every student from one classroom photo or a short audio clip,
            so teachers spend class time teaching — not calling roll.</p>
        </div>
        """
    )

    cols = st.columns(2, gap="medium")
    for col, role in zip(cols, ROLES):
        with col, st.container(border=True, key=f"card_role_{role['key']}"):
            st.markdown(f"### {role['icon']} {role['title']}")
            st.html(
                f'<p class="sc-card-text">{role["text"]}</p><ul class="sc-list">'
                + "".join(f"<li>{p}</li>" for p in role["points"])
                + "</ul>"
            )
            if st.button(
                role["cta"],
                key=f"role_{role['key']}",
                type="primary" if role["key"] == "teacher" else "secondary",
                icon=":material/arrow_forward:",
                icon_position="right",
                width="stretch",
            ):
                st.session_state["login_type"] = role["key"]
                st.rerun()

    st.html(
        """
        <div class="sc-features">
            <div class="sc-feature"><b>Face recognition</b><span>dlib embeddings with an SVM classifier identify every enrolled student in group photos.</span></div>
            <div class="sc-feature"><b>Voice recognition</b><span>Resemblyzer speaker embeddings mark students present from a single recording.</span></div>
            <div class="sc-feature"><b>Cloud sync</b><span>Subjects, enrolments and sessions are stored securely in Supabase.</span></div>
        </div>
        """
    )
    footer()
