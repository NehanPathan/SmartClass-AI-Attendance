import html

import streamlit as st


def subject_card(name, code, section, stats=None, footer_callback=None, key=None):
    """Bordered card for a subject. stats: list of (label, value)."""
    stats_html = ""
    if stats:
        stats_html = '<div class="sc-stats">' + "".join(
            f'<div><div class="sc-stat-value">{value}</div><div class="sc-stat-label">{label}</div></div>'
            for label, value in stats
        ) + "</div>"

    with st.container(border=True, key=f"card_subject_{key or code}"):
        st.html(
            f'<p class="sc-card-title">{html.escape(str(name))}</p>'
            f'<div class="sc-meta"><span class="sc-code">{html.escape(str(code))}</span>'
            f"<span>Section {html.escape(str(section))}</span></div>{stats_html}"
        )
        if footer_callback:
            footer_callback()
