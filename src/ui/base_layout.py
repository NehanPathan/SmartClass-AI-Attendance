import html

import streamlit as st

# Single source of truth for the app's look. Colours mirror .streamlit/config.toml.
_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --sc-accent: #4F46E5;
    --sc-accent-hover: #4338CA;
    --sc-accent-soft: #EEF2FF;
    --sc-text: #18181B;
    --sc-muted: #71717A;
    --sc-border: #E4E4E7;
    --sc-surface: #FFFFFF;
    --sc-bg: #FAFAFA;
    --sc-success: #16A34A;
    --sc-shadow: 0 1px 2px rgba(24, 24, 27, .04), 0 1px 3px rgba(24, 24, 27, .06);
    --sc-shadow-lg: 0 8px 24px -8px rgba(24, 24, 27, .12);
}

/* ---------- Chrome ---------- */
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"],
[data-testid="stDecoration"], .stDeployButton, [data-testid="stAppDeployButton"] {
    display: none !important;
}

.stApp {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    color: var(--sc-text);
    background:
        radial-gradient(1200px 400px at 50% -120px, rgba(79, 70, 229, .07), transparent 70%),
        var(--sc-bg);
}

/* Keep Streamlit's built-in labels and entered values readable in every theme. */
.stApp label,
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stMarkdownContainer"] p {
    color: var(--sc-text);
}
.stApp input,
.stApp textarea,
.stApp [role="combobox"] {
    color: var(--sc-text) !important;
    -webkit-text-fill-color: var(--sc-text) !important;
}
.stApp input::placeholder,
.stApp textarea::placeholder {
    color: #71717A !important;
    -webkit-text-fill-color: #71717A !important;
    opacity: 1;
}

.block-container, [data-testid="stMainBlockContainer"] {
    max-width: 1120px !important;
    padding: 1.25rem 2rem 3rem !important;
}

/* ---------- Typography ---------- */
h1, h2, h3, h4 { font-family: 'Inter', sans-serif !important; color: var(--sc-text); letter-spacing: -0.02em; }
h1 { font-weight: 700 !important; }
h2 { font-size: 1.5rem !important; font-weight: 600 !important; }
h3 { font-size: 1.125rem !important; font-weight: 600 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--sc-muted) !important; opacity: 1 !important; }
[data-testid="stHeaderActionElements"] { display: none !important; }  /* heading anchor links */

/* ---------- Buttons ---------- */
button[kind="primary"], button[kind="secondary"], button[kind="tertiary"],
button[kind="primaryFormSubmit"], button[kind="secondaryFormSubmit"] {
    border-radius: 8px !important;
    font-weight: 500 !important;
    min-height: 2.5rem;
    transition: background-color .15s ease, border-color .15s ease, box-shadow .15s ease, transform .15s ease !important;
}
button[kind="primary"], button[kind="primaryFormSubmit"],
button[data-testid^="stBaseButton-primary"] {
    background: var(--sc-accent) !important;
    border: 1px solid var(--sc-accent) !important;
    color: #fff !important;
    -webkit-text-fill-color: #fff !important;
    box-shadow: 0 1px 2px rgba(79, 70, 229, .25), inset 0 1px 0 rgba(255, 255, 255, .12);
}
button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover,
button[data-testid^="stBaseButton-primary"]:hover {
    background: var(--sc-accent-hover) !important;
    border-color: var(--sc-accent-hover) !important;
}
button[kind="secondary"], button[kind="secondaryFormSubmit"] {
    background: var(--sc-surface) !important;
    border: 1px solid var(--sc-border) !important;
    color: var(--sc-text) !important;
    box-shadow: var(--sc-shadow);
}
button[kind="secondary"]:hover, button[kind="secondaryFormSubmit"]:hover {
    border-color: #D4D4D8 !important;
    background: #F4F4F5 !important;
}
button[kind="tertiary"] { color: var(--sc-muted) !important; }
button[kind="tertiary"]:hover { color: var(--sc-text) !important; }
button:active { transform: translateY(1px); }
button:disabled { opacity: .5; box-shadow: none !important; }

/* ---------- Inputs ---------- */
[data-testid="stForm"] {
    background: var(--sc-surface);
    border: 1px solid var(--sc-border) !important;
    border-radius: 14px !important;
    padding: 1.5rem !important;
    box-shadow: var(--sc-shadow-lg);
    animation: sc-rise .35s ease both;
}
/* White fields with a hairline border instead of the grey theme fill. */
[data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"], [data-testid="stSelectbox"] > div > div {
    background-color: var(--sc-surface) !important;
    border-color: var(--sc-border) !important;
    box-shadow: var(--sc-shadow);
}
[data-testid="stTextInputRootElement"] input,
[data-testid="stTextAreaRootElement"] textarea {
    color: var(--sc-text) !important;
    -webkit-text-fill-color: var(--sc-text) !important;
    caret-color: var(--sc-accent) !important;
}
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within,
[data-testid="stSelectbox"] > div > div:focus-within {
    border-color: var(--sc-accent) !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, .15) !important;
}

/* ---------- Cards: st.container(border=True, key="card_...") ---------- */
[class*="st-key-card"] {
    background: var(--sc-surface);
    border: 1px solid var(--sc-border) !important;
    border-radius: 14px !important;
    padding: 1.25rem !important;
    box-shadow: var(--sc-shadow);
    transition: box-shadow .2s ease, border-color .2s ease, transform .2s ease;
    animation: sc-rise .35s ease both;
}
[class*="st-key-card"]:hover { box-shadow: var(--sc-shadow-lg); border-color: #D4D4D8 !important; }
[class*="st-key-card_role"]:hover { transform: translateY(-2px); }
[class*="st-key-card"] h3 { padding-top: 0 !important; }
[data-testid="stHorizontalBlock"] h3 { padding: 0 !important; }
[data-testid="stHorizontalBlock"] [data-testid="stMarkdownContainer"]:has(h3) { margin-bottom: 0 !important; }  /* undo Streamlit's -1rem so it centres */
[class*="st-key-card"] h3 [data-testid="stIconMaterial"] { color: var(--sc-accent); }

[data-testid="stMetric"] {
    background: var(--sc-surface);
    border: 1px solid var(--sc-border);
    border-radius: 12px;
    padding: 1rem 1.25rem;
    box-shadow: var(--sc-shadow);
    animation: sc-rise .35s ease both;
}
[data-testid="stMetricLabel"] p { color: var(--sc-muted) !important; font-size: .8rem !important; font-weight: 500; }
[data-testid="stMetricValue"] { font-size: 1.75rem !important; font-weight: 600; letter-spacing: -0.02em; }

[data-testid="stDataFrame"], [data-testid="stImage"] img, [data-testid="stCameraInput"] {
    border-radius: 12px; overflow: hidden;
}
[data-testid="stDataFrame"] { border: 1px solid var(--sc-border); background: var(--sc-surface); }

hr { margin: 1.25rem 0 !important; border-color: var(--sc-border) !important; }

/* ---------- Dialogs ---------- */
[data-testid="stDialog"] { background: rgba(24, 24, 27, .42) !important; backdrop-filter: blur(3px); }
[data-testid="stDialog"] > div { background: var(--sc-surface) !important; border-radius: 16px !important; box-shadow: 0 24px 48px -12px rgba(24, 24, 27, .3); }
[data-testid="stDialog"] h2 { font-size: 1.25rem !important; }
[data-testid="stDialog"] [data-testid="stImage"] img { max-width: 260px !important; }
[data-testid="stDialog"] [data-testid="stFullScreenFrame"] > div { margin: 0 auto !important; }

/* ---------- Subject card grid: st.container(key="grid_...") ---------- */
[class*="st-key-grid"] {
    display: grid !important;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 1rem !important;
    align-items: stretch;
}
[class*="st-key-grid"] > div { width: auto !important; height: 100%; }
[class*="st-key-grid"] [class*="st-key-card"] { height: 100%; }

/* ---------- Segmented tabs ---------- */
[data-testid="stButtonGroup"] [role="radiogroup"] button { min-height: 2.5rem; font-weight: 500; }

/* ---------- Custom HTML pieces ---------- */
.sc-brand { display: flex; align-items: center; gap: .6rem; font-weight: 600; font-size: 1.05rem; letter-spacing: -0.01em; color: var(--sc-text); }
.sc-brand-mark {
    width: 30px; height: 30px; border-radius: 8px; display: grid; place-items: center;
    background: linear-gradient(135deg, #6366F1, #4338CA); box-shadow: 0 2px 6px rgba(79, 70, 229, .35);
}
.sc-brand-mark::after {
    content: ""; width: 16px; height: 16px;
    background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23fff' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2'/%3E%3Cpath d='m8.5 12 2.5 2.5 4.5-5'/%3E%3C/svg%3E") center / contain no-repeat;
}
.sc-pill {
    display: inline-flex; align-items: center; gap: .4rem; padding: .25rem .7rem;
    border: 1px solid var(--sc-border); border-radius: 999px; background: var(--sc-surface);
    font-size: .8rem; font-weight: 500; color: var(--sc-muted);
}
.sc-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--sc-success); }
.sc-hero { text-align: center; padding: 3.5rem 0 2.5rem; animation: sc-rise .5s ease both; }
.sc-hero h1 { font-size: clamp(2.1rem, 5vw, 3.4rem) !important; line-height: 1.08 !important; letter-spacing: -0.035em !important; margin: 1.1rem auto .9rem !important; max-width: 760px; padding: 0 !important; }
.sc-hero h1 span { color: var(--sc-accent); }
.sc-hero p { font-size: 1.1rem; color: var(--sc-muted); max-width: 640px; margin: 0 auto; line-height: 1.6; }
.sc-page-title { margin: 1.75rem 0 1.25rem; }
.sc-page-title.center { text-align: center; }
.sc-page-title h2 { margin: 0 !important; padding: 0 !important; font-size: 1.6rem !important; }
.sc-page-title p { margin: .3rem 0 0; color: var(--sc-muted); }
.sc-icon {
    width: 40px; height: 40px; border-radius: 10px; display: grid; place-items: center;
    background: var(--sc-accent-soft); color: var(--sc-accent); margin-bottom: .75rem;
}
.sc-card-title { font-size: 1.05rem; font-weight: 600; margin: 0 0 .25rem; color: var(--sc-text); }
.sc-card-text { color: var(--sc-muted); font-size: .92rem; line-height: 1.55; margin: 0; }
.sc-list { list-style: none; padding: 0 !important; margin: .9rem 0 .25rem !important; }
.sc-list li { font-size: .9rem; color: #3F3F46; padding: .2rem 0 .2rem 1.1rem; margin: 0 !important; position: relative; }
.sc-list li::before { content: ""; position: absolute; left: 0; top: .7rem; width: 6px; height: 6px; border-radius: 50%; background: var(--sc-accent); }
.sc-meta { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; margin: .35rem 0 .9rem; color: var(--sc-muted); font-size: .85rem; }
.sc-code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: .78rem; padding: .1rem .45rem; border-radius: 6px; background: var(--sc-accent-soft); color: var(--sc-accent); font-weight: 600; }
.sc-stats { display: flex; gap: 1.75rem; padding-top: .9rem; border-top: 1px solid var(--sc-border); }
.sc-stat-value { font-size: 1.25rem; font-weight: 600; letter-spacing: -0.02em; color: var(--sc-text); }
.sc-stat-label { font-size: .72rem; color: var(--sc-muted); text-transform: uppercase; letter-spacing: .05em; }
.sc-features { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: var(--sc-border); border: 1px solid var(--sc-border); border-radius: 14px; overflow: hidden; margin-top: 2.5rem; }
.sc-feature { background: var(--sc-surface); padding: 1.25rem 1.4rem; }
.sc-feature b { display: block; font-size: .92rem; margin-bottom: .2rem; color: var(--sc-text); }
.sc-feature span { font-size: .85rem; color: var(--sc-muted); line-height: 1.5; }
.sc-footer { margin-top: 3.5rem; padding-top: 1.25rem; border-top: 1px solid var(--sc-border); display: flex; justify-content: space-between; flex-wrap: wrap; gap: .5rem; color: var(--sc-muted); font-size: .82rem; }
.sc-user { text-align: right; font-size: .85rem; color: var(--sc-muted); line-height: 1.3; }
.sc-user b { color: var(--sc-text); font-weight: 600; }

@keyframes sc-rise { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }

/* ---------- Mobile ---------- */
@media (max-width: 640px) {
    .sc-features { grid-template-columns: 1fr; }
    .block-container, [data-testid="stMainBlockContainer"] { padding: 1rem 1rem 2rem !important; }
    .sc-hero { padding: 2rem 0 1.5rem; }
    .sc-hero p { font-size: 1rem; }
    .sc-page-title { margin: 1.25rem 0 1rem; }
    .sc-page-title h2 { font-size: 1.4rem !important; }
    .sc-user { display: none; }
    .sc-footer { flex-direction: column; align-items: center; text-align: center; gap: .25rem; margin-top: 2.5rem; font-size: .78rem; }

    /* Metric rows stay three-across instead of stacking into tall cards. */
    [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]):not(:has([data-testid="stHorizontalBlock"])) {
        flex-wrap: nowrap !important; gap: .5rem !important;
    }
    [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]):not(:has([data-testid="stHorizontalBlock"])) > [data-testid="stColumn"] {
        min-width: 0 !important; width: auto !important; flex: 1 1 0 !important;
    }
    [data-testid="stMetric"] { padding: .7rem .8rem; border-radius: 10px; }
    [data-testid="stMetricLabel"] p { font-size: .72rem !important; white-space: normal !important; }
    [data-testid="stMetricValue"] { font-size: 1.3rem !important; }

    /* Tabs: one full-width row, labels only. */
    [data-testid="stElementContainer"]:has(> [data-testid="stButtonGroup"]),
    [data-testid="stButtonGroup"], [data-testid="stButtonGroup"] [role="radiogroup"] { width: 100% !important; }
    [data-testid="stButtonGroup"] [role="radiogroup"] { display: flex; flex-wrap: nowrap !important; max-width: none !important; }
    [data-testid="stButtonGroup"] [role="radiogroup"] button { flex: 1 1 auto; min-width: 0; padding: .5rem .4rem; }
    [data-testid="stButtonGroup"] [role="radiogroup"] button p { font-size: .875rem; white-space: nowrap; }

    [class*="st-key-card"] { padding: 1rem !important; }
    [data-testid="stForm"] { padding: 1.1rem !important; }
    [data-testid="stDialog"] > div { margin: .75rem !important; }
    [data-testid="stDialog"] [data-testid="stImage"] img { max-width: 200px !important; }
    /* 16px stops iOS Safari zooming into focused fields. */
    input, textarea { font-size: 16px !important; }
}
@media (max-width: 420px) {
    [data-testid="stButtonGroup"] [role="radiogroup"] button span:has(> [data-testid="stIconMaterial"]) { display: none; }
}
@media (pointer: coarse) {
    button[kind="primary"], button[kind="secondary"], button[kind="primaryFormSubmit"],
    button[kind="secondaryFormSubmit"], [data-testid="stButtonGroup"] [role="radiogroup"] button { min-height: 44px; }
}
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>
"""


def style_base_layout():
    st.html(_CSS)


def page_title(title, subtitle="", center=False):
    sub = f"<p>{html.escape(subtitle)}</p>" if subtitle else ""
    cls = "sc-page-title center" if center else "sc-page-title"
    st.html(f'<div class="{cls}"><h2>{html.escape(title)}</h2>{sub}</div>')
