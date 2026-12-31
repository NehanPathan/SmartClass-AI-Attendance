import html

import streamlit as st

BRAND_MARK = '<span class="sc-brand-mark"></span>'  # icon drawn in base_layout.py CSS


def header(action_label=None, on_action=None, user_name=None, user_role=None):
    """Top bar: brand on the left, optional signed-in user + one action on the right."""
    # Horizontal container (not columns) so the bar stays on one row on mobile.
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.html(f'<div class="sc-brand">{BRAND_MARK}SmartClass</div>', width="content")
        with st.container(horizontal=True, vertical_alignment="center", width="content"):
            if user_name:
                st.html(
                    f'<div class="sc-user"><b>{html.escape(user_name)}</b><br/>{user_role or ""}</div>',
                    width="content",
                )
            if action_label and st.button(action_label, key="header_action", type="secondary"):
                on_action()
                st.rerun()
