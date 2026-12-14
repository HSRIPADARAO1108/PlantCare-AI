"""PlantCare AI — premium Streamlit research prototype.

Run from the repository root:
    streamlit run app.py

Project assets expected relative to this file:
    models/deit_seed0.pt
    models/pv_classes_recovered.json
    modules/prediction.py
    modules/safety.py
    data/disease_information.csv
    data/treatment_database.csv

This UI does not retrain or modify the existing DeiT-Small model.
"""

from __future__ import annotations

import html
import sys
from datetime import datetime
from pathlib import Path
import textwrap
from typing import Any
from urllib.parse import urlparse

import numpy as np
import streamlit as st


# -----------------------------------------------------------------------------
# Application setup and project paths
# -----------------------------------------------------------------------------
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

st.set_page_config(
    page_title="PlantCare AI | Botanical Intelligence",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = APP_DIR / "data"
MODEL_DIR = APP_DIR / "models"
DISEASE_CSV = DATA_DIR / "disease_information.csv"
TREATMENT_CSV = DATA_DIR / "treatment_database.csv"
CHECKPOINT = MODEL_DIR / "deit_seed0.pt"
CLASS_FILE = MODEL_DIR / "pv_classes_recovered.json"
MAX_HISTORY = 25

REQUIRED_FILES = [
    APP_DIR / "modules" / "prediction.py",
    APP_DIR / "modules" / "safety.py",
    CHECKPOINT,
    CLASS_FILE,
    DISEASE_CSV,
    TREATMENT_CSV,
]
missing_files = [p.relative_to(APP_DIR).as_posix() for p in REQUIRED_FILES if not p.is_file()]
if missing_files:
    st.error("PlantCare AI cannot start because required project files are missing.")
    for item in missing_files:
        st.code(item)
    st.info("Restore the original model, class mapping, Python modules and CSV files in their expected folders.")
    st.stop()

try:
    from modules import prediction, safety
except Exception as exc:  # dependency/import errors should be visible in Streamlit
    st.error("Could not import the existing PlantCare AI model or safety modules.")
    st.exception(exc)
    st.stop()


# -----------------------------------------------------------------------------
# Premium botanical design system
# -----------------------------------------------------------------------------
CUSTOM_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600;1,700&display=swap');

:root {
  --bg: #06140d;
  --bg-2: #0a1d12;
  --surface: #0d2417;
  --surface-2: #112d1c;
  --surface-3: #173824;
  --line: rgba(206, 242, 190, .13);
  --line-strong: rgba(206, 242, 190, .23);
  --text: #f1f5e9;
  --muted: #9eaf9e;
  --lime: #d8ff43;
  --lime-2: #b5e92f;
  --mint: #a5d7a0;
  --amber: #ffbf57;
  --red: #ff8175;
  --shadow: 0 24px 70px rgba(0, 0, 0, .24);
}

html, body, [class*="css"], .stApp {
  font-family: 'DM Sans', sans-serif;
  color: var(--text);
}
.stApp {
  background:
    radial-gradient(ellipse at 77% -8%, rgba(105, 154, 48, .17), transparent 35rem),
    radial-gradient(ellipse at 4% 35%, rgba(25, 93, 52, .13), transparent 30rem),
    linear-gradient(145deg, #06140d 0%, #08190f 52%, #06140d 100%);
}
.block-container {
  max-width: 1540px;
  padding: 1.35rem 2.2rem 3.2rem;
}
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

h1, h2, h3, h4, p, label { color: var(--text); }
h1, h2, h3, h4 { letter-spacing: -.035em; }
h1 { font-weight: 800; }
h2 { font-weight: 800; margin-top: .65rem; }
p { line-height: 1.65; }
[data-testid="stMarkdownContainer"] p { color: #d4dfd1; }
[data-testid="stCaptionContainer"] { color: var(--muted); }

/* Sidebar */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #07180f 0%, #0b2415 60%, #07180f 100%);
  border-right: 1px solid var(--line);
  min-width: 265px;
}
section[data-testid="stSidebar"] > div { padding: 1.25rem 1rem 1.6rem; }
section[data-testid="stSidebar"] * { color: #eaf2e6; }
section[data-testid="stSidebar"] hr { border-color: var(--line); margin: 1.15rem 0; }
section[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap: .38rem; }
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
  border: 1px solid transparent;
  border-radius: 13px;
  padding: .62rem .72rem;
  min-height: 2.7rem;
  font-weight: 650;
  transition: .18s ease;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
  background: rgba(216,255,67,.08);
  border-color: rgba(216,255,67,.16);
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label p { color: #eaf2e6; }
section[data-testid="stSidebar"] [data-testid="stRadio"] input:checked + div { color: var(--lime); }
section[data-testid="stSidebar"] [data-testid="stSelectbox"] label { color: var(--muted); font-size: .8rem; }

/* Brand, page headers and top status */
.brand-lockup { display:flex; align-items:center; gap: .75rem; padding:.25rem .2rem 1rem; }
.brand-symbol {
  display:grid; place-items:center; width:43px; height:43px; border-radius:15px;
  background:linear-gradient(145deg, #dfff4d, #89c72b); color:#10230f;
  box-shadow:0 7px 24px rgba(190,245,55,.18); font-size:1.45rem;
}
.brand-name { font-size:1.18rem; line-height:1.1; font-weight:800; letter-spacing:-.04em; color:#f7faef; }
.brand-sub { color:#93a895; font-size:.69rem; letter-spacing:.09em; text-transform:uppercase; margin-top:.27rem; }
.side-note { border:1px solid var(--line); background:rgba(255,255,255,.025); border-radius:14px; padding:.8rem; color:#98ac9b; font-size:.75rem; line-height:1.5; }
.topline { display:flex; align-items:center; justify-content:space-between; gap:1rem; margin:0 0 1.1rem; }
.kicker { color:var(--lime); font:500 .68rem 'DM Mono',monospace; letter-spacing:.18em; text-transform:uppercase; }
.page-title { color:#f3f7ed; font-size:clamp(1.8rem,3vw,2.65rem); line-height:1.08; font-weight:800; letter-spacing:-.055em; margin:.35rem 0 .45rem; }
.page-subtitle { color:#9fb09f; font-size:.97rem; max-width:780px; line-height:1.6; }
.status-pill { display:inline-flex; align-items:center; gap:.45rem; border:1px solid rgba(216,255,67,.22); color:var(--lime); background:rgba(216,255,67,.07); border-radius:999px; padding:.42rem .7rem; font-size:.7rem; font-weight:700; white-space:nowrap; }
.pulse-dot { width:7px; height:7px; border-radius:99px; background:var(--lime); box-shadow:0 0 0 4px rgba(216,255,67,.12); }

/* Hero */
.hero-wrap {
  position:relative; overflow:hidden; isolation:isolate; border-radius:30px;
  border:1px solid rgba(216,255,67,.2); padding:clamp(1.45rem,3vw,3.25rem);
  background:
    radial-gradient(circle at 83% 25%, rgba(211,255,58,.16), transparent 17rem),
    radial-gradient(circle at 76% 105%, rgba(74,145,56,.25), transparent 20rem),
    linear-gradient(115deg, #0b2415 0%, #0d2b19 54%, #102c18 100%);
  box-shadow:var(--shadow); margin:.35rem 0 1.3rem;
}
.hero-wrap:before, .hero-wrap:after { content:""; position:absolute; border:1px solid rgba(216,255,67,.12); border-radius:50%; z-index:-1; }
.hero-wrap:before { width:420px; height:420px; right:-90px; top:-225px; box-shadow:0 0 0 42px rgba(216,255,67,.025),0 0 0 86px rgba(216,255,67,.018); }
.hero-wrap:after { width:250px; height:250px; right:22%; bottom:-205px; }
.hero-grid { display:grid; grid-template-columns:1.13fr .87fr; align-items:center; gap:2rem; }
.hero-eyebrow { color:var(--lime); text-transform:uppercase; letter-spacing:.19em; font:500 .68rem 'DM Mono',monospace; }
.hero-title { color:#f7f9ef; font:700 clamp(2.65rem,5vw,5.25rem)/.99 'Playfair Display',serif; letter-spacing:-.055em; margin:.8rem 0 1rem; max-width:730px; }
.hero-title em { color:var(--lime); font-weight:600; }
.hero-copy { color:#b7c9b7; max-width:570px; font-size:1.03rem; line-height:1.7; }
.hero-actions { display:flex; gap:.7rem; flex-wrap:wrap; margin-top:1.4rem; }
.hero-art { min-height:290px; position:relative; display:grid; place-items:center; }
.leaf-orbit { position:absolute; width:min(29vw,340px); aspect-ratio:1; border:1px solid rgba(216,255,67,.34); border-radius:50%; box-shadow:0 0 0 24px rgba(216,255,67,.025), inset 0 0 55px rgba(216,255,67,.045); }
.leaf-orbit:before, .leaf-orbit:after { content:""; position:absolute; border:1px solid rgba(216,255,67,.22); border-radius:50%; inset:19px; }
.leaf-orbit:after { inset:43px; }
.leaf-graphic { position:relative; width:min(20vw,230px); min-width:170px; filter:drop-shadow(0 20px 35px rgba(0,0,0,.38)); transform:rotate(-14deg); }
.scan-tag { position:absolute; top:14%; right:1%; background:rgba(4,17,10,.78); border:1px solid rgba(216,255,67,.28); color:#eaff9a; border-radius:12px; padding:.6rem .75rem; font:.65rem 'DM Mono',monospace; backdrop-filter:blur(12px); }
.scan-tag span { display:block; color:#94a895; font-size:.58rem; margin-top:.25rem; }
.hero-foot { display:flex; align-items:center; gap:.75rem; color:#95ab98; font-size:.76rem; margin-top:1.4rem; padding-top:1rem; border-top:1px solid rgba(218,242,204,.11); }
.hero-foot b { color:#e1f2d8; }

/* Cards and grids */
.section-head { display:flex; justify-content:space-between; align-items:end; gap:1rem; margin:1.6rem 0 .85rem; }
.section-title { font-size:1.25rem; font-weight:800; color:#f3f7ed; letter-spacing:-.04em; }
.section-caption { color:#8da18f; font-size:.78rem; margin-top:.22rem; }
.feature-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.8rem; }
.feature-card {
  position:relative; overflow:hidden; min-height:164px; border-radius:19px; padding:1.15rem;
  background:linear-gradient(145deg,rgba(20,53,32,.92),rgba(11,32,19,.96));
  border:1px solid var(--line); box-shadow:0 12px 30px rgba(0,0,0,.13);
}
.feature-card:after { content:""; position:absolute; width:110px; height:110px; border:1px solid rgba(216,255,67,.12); border-radius:50%; right:-42px; bottom:-57px; box-shadow:0 0 0 15px rgba(216,255,67,.025); }
.feature-icon { display:grid; place-items:center; width:38px;height:38px;border-radius:13px;background:rgba(216,255,67,.1);color:var(--lime);font-size:1.15rem;margin-bottom:.8rem; }
.feature-title { color:#eff6e8; font-size:.96rem; font-weight:800; margin-bottom:.36rem; }
.feature-copy { color:#95a897; font-size:.77rem; line-height:1.5; }
.panel {
  border:1px solid var(--line); border-radius:19px; padding:1.1rem 1.2rem;
  background:linear-gradient(145deg,rgba(18,46,27,.92),rgba(10,29,17,.96));
  box-shadow:0 15px 40px rgba(0,0,0,.12); margin-bottom:.85rem;
}
.panel-soft { background:rgba(255,255,255,.025); border:1px solid var(--line); border-radius:16px; padding:1rem; }
.panel-label { color:#93a893; font:500 .65rem 'DM Mono',monospace; letter-spacing:.14em; text-transform:uppercase; }
.panel-heading { color:#f0f6e9; font-size:1.05rem; font-weight:800; margin:.3rem 0 .5rem; }
.panel-copy { color:#9eaf9e; font-size:.82rem; line-height:1.6; }
.metric-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.7rem; margin:.9rem 0; }
.metric-tile { border:1px solid var(--line); border-radius:16px; padding:.9rem 1rem; background:linear-gradient(145deg,rgba(19,51,29,.92),rgba(10,29,17,.96)); min-width:0; }
.metric-value { color:#f2f8e9; font-size:1.75rem; line-height:1; font-weight:800; letter-spacing:-.06em; }
.metric-value.lime { color:var(--lime); }
.metric-name { color:#9caf9e; font-size:.72rem; margin-top:.45rem; line-height:1.35; }

/* Treatment records */
.treatment-record {
  border:1px solid var(--line-strong); border-radius:19px; overflow:hidden; margin:.8rem 0;
  background:linear-gradient(140deg,rgba(18,49,29,.95),rgba(9,27,16,.98));
  box-shadow:0 14px 38px rgba(0,0,0,.16);
}
.treatment-record-head { display:flex; align-items:flex-start; justify-content:space-between; gap:1rem; padding:1rem 1.1rem .8rem; border-bottom:1px solid var(--line); }
.treatment-record-title { color:#f1f7e9; font-weight:800; font-size:1rem; line-height:1.35; }
.treatment-record-meta { color:#94a995; font-size:.72rem; margin-top:.3rem; line-height:1.5; }
.treatment-record-body { display:grid; grid-template-columns:1.2fr .8fr; gap:1rem; padding:1rem 1.1rem 1.1rem; }
.record-section-title { color:var(--lime); font-size:.7rem; font:500 .66rem 'DM Mono',monospace; text-transform:uppercase; letter-spacing:.12em; margin-bottom:.55rem; }
.record-text { color:#c3d0bf; font-size:.83rem; line-height:1.65; white-space:pre-wrap; }
.record-source { border-left:1px solid var(--line); padding-left:1rem; }
.record-facts { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.45rem; margin-top:.8rem; }
.record-fact { background:rgba(255,255,255,.035); border:1px solid var(--line); border-radius:10px; padding:.55rem .65rem; min-width:0; }
.record-fact-label { color:#91a791; font:500 .58rem 'DM Mono',monospace; text-transform:uppercase; letter-spacing:.08em; }
.record-fact-value { color:#d9e6d4; font-size:.72rem; margin-top:.2rem; overflow-wrap:anywhere; }
.status-badge { display:inline-flex; align-items:center; gap:.32rem; border-radius:999px; padding:.34rem .55rem; font-size:.64rem; font-weight:800; white-space:nowrap; }
.status-draft { color:#ffd28a; background:rgba(255,191,87,.1); border:1px solid rgba(255,191,87,.25); }
.status-verified { color:#c9ff9d; background:rgba(172,232,104,.1); border:1px solid rgba(172,232,104,.25); }
.status-info { color:#bcdcc1; background:rgba(165,215,160,.08); border:1px solid rgba(165,215,160,.2); }
.data-alert { border:1px solid rgba(255,191,87,.35); border-radius:17px; padding:1rem 1.1rem; background:linear-gradient(110deg,rgba(85,54,18,.3),rgba(50,36,17,.2)); color:#f4d7a4; margin:.9rem 0; }
.data-alert strong { color:#ffd27d; }
.good-alert { border:1px solid rgba(216,255,67,.22); border-radius:16px; padding:.9rem 1rem; background:rgba(216,255,67,.055); color:#d4e3cf; margin:.8rem 0; }
.empty-state { border:1px dashed rgba(180,213,173,.25); border-radius:17px; padding:1.4rem; text-align:center; background:rgba(255,255,255,.018); }
.empty-state-icon { color:var(--lime); font-size:1.5rem; margin-bottom:.4rem; }
.empty-state-title { color:#e9f2e5; font-weight:800; margin-bottom:.25rem; }
.empty-state-copy { color:#91a693; font-size:.8rem; line-height:1.5; }

/* Analysis results */
.result-hero { border:1px solid rgba(216,255,67,.26); border-radius:22px; padding:1.25rem; background:radial-gradient(circle at 90% 15%,rgba(216,255,67,.13),transparent 13rem),linear-gradient(140deg,#183c22,#0d2918); margin:.6rem 0 1rem; }
.result-label { color:#a7bd9f; font:500 .63rem 'DM Mono',monospace; letter-spacing:.16em; text-transform:uppercase; }
.result-name { color:#f4f8ec; font:700 clamp(1.3rem,2.5vw,2rem) 'Playfair Display',serif; margin:.45rem 0; overflow-wrap:anywhere; }
.result-score { color:var(--lime); font-size:1.35rem; font-weight:800; }
.pred-row { display:grid; grid-template-columns:26px minmax(0,1fr) 66px; align-items:center; gap:.65rem; margin:.7rem 0; }
.pred-rank { color:var(--lime); font:.7rem 'DM Mono',monospace; }
.pred-name { color:#dce7d8; font-size:.8rem; overflow-wrap:anywhere; }
.pred-score { color:#c6d6c1; text-align:right; font:.72rem 'DM Mono',monospace; }
.pred-track { grid-column:2 / 4; height:5px; border-radius:99px; background:rgba(255,255,255,.09); overflow:hidden; margin-top:-.35rem; }
.pred-fill { height:100%; border-radius:99px; background:linear-gradient(90deg,#8bcf34,#e1ff5a); }

/* Inputs and native Streamlit elements */
.stButton > button, .stDownloadButton > button {
  border-radius:13px !important; min-height:2.8rem !important; font-weight:800 !important;
  border:1px solid rgba(216,255,67,.22) !important; background:rgba(216,255,67,.07) !important;
  color:#eaf5d9 !important; transition:all .18s ease !important;
}
.stButton > button:hover, .stDownloadButton > button:hover { border-color:var(--lime) !important; transform:translateY(-1px); background:rgba(216,255,67,.12) !important; }
/* Primary CTA contrast: Streamlit DOM differs slightly across versions. */
.stButton > button[kind="primary"],
div[data-testid="stButton"] > button[data-testid="stBaseButton-primary"],
div[data-testid="stButton"] > button[kind="primary"],
button[data-testid="stBaseButton-primary"] {
  background:linear-gradient(105deg,#dfff4f,#b7ee35) !important;
  color:#10200e !important;
  -webkit-text-fill-color:#10200e !important;
  border:0 !important;
  font-weight:850 !important;
  text-shadow:none !important;
  opacity:1 !important;
  box-shadow:0 8px 25px rgba(196,240,55,.17) !important;
}
.stButton > button[kind="primary"] *,
div[data-testid="stButton"] > button[data-testid="stBaseButton-primary"] *,
div[data-testid="stButton"] > button[kind="primary"] *,
button[data-testid="stBaseButton-primary"] * {
  color:#10200e !important;
  -webkit-text-fill-color:#10200e !important;
  opacity:1 !important;
}
.stTextInput input, .stSelectbox div[data-baseweb="select"] > div, .stTextArea textarea {
  background:#0d2417 !important; color:#ecf5e6 !important; border-color:rgba(206,242,190,.18) !important; border-radius:12px !important;
}
.stTextInput label, .stSelectbox label, .stFileUploader label, .stTextArea label { color:#b2c2af !important; font-weight:650 !important; }
div[data-testid="stFileUploader"] { background:rgba(216,255,67,.025); border:1.5px dashed rgba(216,255,67,.38); border-radius:18px; padding:.7rem; }
div[data-testid="stFileUploader"] section { background:transparent; }
div[data-testid="stFileUploader"] button { border-radius:10px; }
.stProgress > div > div { background:linear-gradient(90deg,#8bcf34,#e1ff5a) !important; }
div[data-testid="stMetric"] { background:#102a1a; border:1px solid var(--line); padding:.85rem; border-radius:14px; }
div[data-testid="stMetricLabel"] { color:#9eaf9e !important; }
div[data-testid="stMetricValue"] { color:#f0f7e8 !important; }
.stAlert { border-radius:14px !important; }
details[data-testid="stExpander"] { border:1px solid var(--line) !important; border-radius:15px !important; background:rgba(255,255,255,.02) !important; }
details[data-testid="stExpander"] summary { color:#eaf2e6 !important; }
[data-testid="stTabs"] button { color:#cbd8c7 !important; font-weight:700 !important; }
[data-testid="stTabs"] button[aria-selected="true"] { color:var(--lime) !important; }
hr { border-color:var(--line) !important; }

/* Responsive layouts */
@media (max-width: 1050px) {
  .block-container { padding:1.1rem 1.35rem 2.4rem; }
  .feature-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .hero-grid { grid-template-columns:1fr .65fr; gap:1rem; }
  .metric-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
}
@media (max-width: 760px) {
  .block-container { padding:.8rem .8rem 2rem !important; }
  .hero-wrap { padding:1.25rem !important; border-radius:21px; }
  .hero-grid { grid-template-columns:1fr; gap:.25rem; }
  .hero-title { font-size:clamp(2.4rem,11vw,3.5rem); max-width:100%; }
  .hero-copy { font-size:.91rem; }
  .hero-art { min-height:175px; margin-top:.35rem; }
  .leaf-orbit { width:170px; }
  .leaf-graphic { width:130px; min-width:130px; }
  .scan-tag { top:2%; right:1%; }
  .hero-foot { align-items:flex-start; line-height:1.5; }
  .feature-grid { grid-template-columns:1fr 1fr; gap:.55rem; }
  .feature-card { min-height:145px; padding:.85rem; }
  .feature-title { font-size:.85rem; }
  .feature-copy { font-size:.71rem; }
  .metric-grid { grid-template-columns:1fr 1fr; gap:.5rem; }
  .metric-tile { padding:.75rem; }
  .metric-value { font-size:1.4rem; }
  .topline { align-items:flex-start; flex-direction:column; }
  .page-title { font-size:1.8rem; }
  .treatment-record-head { flex-direction:column; gap:.55rem; }
  .treatment-record-body { grid-template-columns:1fr; }
  .record-source { border-left:0; border-top:1px solid var(--line); padding: .8rem 0 0; }
  .record-facts { grid-template-columns:1fr; }
  .pred-row { grid-template-columns:22px minmax(0,1fr) 58px; }
  .stButton > button, .stDownloadButton > button { width:100% !important; }
  .treatment-record-title, .record-text, .record-fact-value { overflow-wrap:anywhere; word-break:normal; }
  .treatment-record { max-width:100%; }
  div[data-testid="stHorizontalBlock"] { flex-wrap:wrap !important; gap:.55rem !important; }
  div[data-testid="stHorizontalBlock"] > div[data-testid="column"] { flex:1 1 100% !important; min-width:100% !important; width:100% !important; }
  div[data-testid="stFileUploader"] { padding:.45rem; }
  [data-testid="stImage"] img { border-radius:15px; }
}
@media (max-width: 390px) {
  .feature-grid { grid-template-columns:1fr; }
  .metric-grid { grid-template-columns:1fr 1fr; }
  .hero-title { font-size:2.25rem; }
  .brand-name { font-size:1.05rem; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition:none !important; animation:none !important; scroll-behavior:auto !important; }
}
"""
st.markdown(f"<style>{CUSTOM_CSS}</style>", unsafe_allow_html=True)


def render_html_block(markup: str) -> None:
    """Render app-generated HTML as HTML, not as an indented Markdown code block.

    Dynamic CSV values must be escaped with safe_text() before being inserted.
    st.html is used where available; older Streamlit releases use Markdown's
    explicit unsafe_allow_html fallback.
    """
    clean_markup = textwrap.dedent(markup).strip()
    if not clean_markup:
        return
    html_renderer = getattr(st, "html", None)
    if callable(html_renderer):
        html_renderer(clean_markup)
    else:
        st.markdown(clean_markup, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# State, data access, and model inference
# -----------------------------------------------------------------------------
PAGES = [
    "Overview",
    "Analyse leaf",
    "Disease library",
    "Treatment guide",
    "History",
    "Research",
]

DEFAULTS: dict[str, Any] = {
    "page": "Overview",
    "history": [],
    "latest": None,
    "region": "India",
    "upload_key": 0,
    "treat_class": "",
    "show_result_details": False,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


@st.cache_resource(show_spinner="Loading the trained DeiT-Small model…")
def load_model():
    """Load the existing checkpoint once per Streamlit process."""
    return prediction.load_prediction_model()


@st.cache_data(show_spinner=False)
def load_classes() -> list[str]:
    return list(prediction.load_class_names())


@st.cache_data(show_spinner=False)
def load_disease_rows() -> list[dict[str, str]]:
    return safety.load_rows(DISEASE_CSV)


@st.cache_data(show_spinner=False)
def load_treatment_rows() -> list[dict[str, str]]:
    return safety.load_rows(TREATMENT_CSV)


def crop_of(class_name: str) -> str:
    return str(class_name).partition("___")[0].replace("_", " ").strip()


def pretty(class_name: str) -> str:
    crop, sep, disease = str(class_name).partition("___")
    crop = crop.replace("_", " ").strip()
    disease = disease.replace("_", " ").strip()
    return f"{crop} · {disease}" if sep else crop


def safe_text(value: Any) -> str:
    return html.escape(str(value or "").strip(), quote=True)


def valid_source_url(value: str) -> bool:
    try:
        parsed = urlparse(str(value).strip())
        return parsed.scheme == "https" and bool(parsed.netloc)
    except Exception:
        return False


def crop_names(classes: list[str]) -> list[str]:
    return sorted({crop_of(item) for item in classes})


def rank_predictions(probabilities: np.ndarray, class_names: list[str], indices: list[int] | None = None, limit: int = 3) -> list[dict[str, Any]]:
    values = np.asarray(probabilities, dtype=np.float64).reshape(-1)
    if values.size != len(class_names):
        raise ValueError(f"Model returned {values.size} scores for {len(class_names)} classes.")
    candidates = list(range(len(class_names))) if indices is None else list(indices)
    if not candidates:
        return []
    ranked = sorted(candidates, key=lambda idx: float(values[idx]), reverse=True)[:limit]
    return [
        {"rank": position, "class_name": class_names[idx], "score": float(values[idx] * 100.0)}
        for position, idx in enumerate(ranked, 1)
    ]


def rank_crop_conditioned(probabilities: np.ndarray, class_names: list[str], selected_crop: str, limit: int = 3) -> list[dict[str, Any]]:
    """Renormalize the selected crop's class mass for a conditional comparison.

    These are conditional softmax scores over the classes belonging to the chosen
    crop. They are not calibrated probabilities of correctness.
    """
    values = np.asarray(probabilities, dtype=np.float64).reshape(-1)
    indices = [i for i, name in enumerate(class_names) if crop_of(name).casefold() == selected_crop.casefold()]
    if not indices:
        return []
    crop_mass = float(values[indices].sum())
    if not np.isfinite(crop_mass) or crop_mass <= 0:
        return []
    conditional = np.zeros_like(values)
    conditional[indices] = values[indices] / crop_mass
    return rank_predictions(conditional, class_names, indices=indices, limit=limit)


def run_prediction(image, selected_crop: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    model, class_names = load_model()
    output = prediction.predict_image(image, model, class_names)
    if not isinstance(output, dict) or "probabilities" not in output:
        raise ValueError("The prediction module must return a dictionary containing 'probabilities'.")
    probabilities = np.asarray(output["probabilities"], dtype=np.float64).reshape(-1)
    if probabilities.size != len(class_names):
        raise ValueError("The model output size does not match the saved class mapping.")
    if not np.all(np.isfinite(probabilities)):
        raise ValueError("The model returned invalid scores. Please try another image.")
    overall = rank_predictions(probabilities, class_names, limit=3)
    crop_conditioned = rank_crop_conditioned(probabilities, class_names, selected_crop, limit=3)
    return crop_conditioned, overall


def store_analysis(image, filename: str, selected_crop: str, quality: dict[str, Any]) -> None:
    try:
        with st.spinner("Reading leaf features with DeiT-Small…"):
            crop_predictions, overall_predictions = run_prediction(image, selected_crop)
        if not crop_predictions or not overall_predictions:
            raise ValueError("No predictions were returned for this image.")

        result = {
            "filename": filename,
            "crop": selected_crop,
            "predictions": crop_predictions,
            "overall": overall_predictions,
            "quality": quality,
            "time": datetime.now().strftime("%d %b %Y · %I:%M %p"),
        }
        st.session_state.latest = result
        st.session_state.show_result_details = True
        thumb = image.copy()
        thumb.thumbnail((260, 260))
        st.session_state.history.append({**result, "thumb": thumb})
        st.session_state.history = st.session_state.history[-MAX_HISTORY:]
        st.success("Analysis complete. Review the results and their limitations below.")
    except Exception as exc:
        st.error(f"Prediction could not be completed: {exc}")


# -----------------------------------------------------------------------------
# Reusable visual components
# -----------------------------------------------------------------------------
def page_header(kicker: str, title: str, subtitle: str, badge: str = "RESEARCH PROTOTYPE") -> None:
    st.markdown(
        f"""
        <div class="topline">
          <div>
            <div class="kicker">{safe_text(kicker)}</div>
            <div class="page-title">{safe_text(title)}</div>
            <div class="page-subtitle">{safe_text(subtitle)}</div>
          </div>
          <div class="status-pill"><span class="pulse-dot"></span>{safe_text(badge)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_heading(title: str, caption: str = "") -> None:
    st.markdown(
        f'<div class="section-head"><div><div class="section-title">{safe_text(title)}</div>'
        f'<div class="section-caption">{safe_text(caption)}</div></div></div>',
        unsafe_allow_html=True,
    )


def empty_state(icon: str, title: str, copy: str) -> None:
    st.markdown(
        f'<div class="empty-state"><div class="empty-state-icon">{safe_text(icon)}</div>'
        f'<div class="empty-state-title">{safe_text(title)}</div>'
        f'<div class="empty-state-copy">{safe_text(copy)}</div></div>',
        unsafe_allow_html=True,
    )


def metric_tiles(items: list[tuple[str, str, str]]) -> None:
    chunks = []
    for value, label, modifier in items:
        cls = "metric-value lime" if modifier == "lime" else "metric-value"
        chunks.append(
            f'<div class="metric-tile"><div class="{cls}">{safe_text(value)}</div>'
            f'<div class="metric-name">{safe_text(label)}</div></div>'
        )
    st.markdown(f'<div class="metric-grid">{"".join(chunks)}</div>', unsafe_allow_html=True)


def nav_to(page: str, treatment_class: str = "") -> None:
    """Navigation callback; Streamlit runs callbacks before the next render."""
    st.session_state.page = page
    if treatment_class:
        st.session_state.treat_class = treatment_class
        target_crop = crop_of(treatment_class)
        st.session_state.treatment_crop = target_crop
        st.session_state[f"treatment_disease_{target_crop}"] = treatment_class


def render_record_status(row: dict[str, str]) -> tuple[bool, str]:
    verified = safety.is_verified(row)
    return verified, ("REVIEWED RECORD" if verified else "UNVERIFIED SOURCE NOTE")


def render_disease_record(class_name: str, compact: bool = False) -> None:
    rows = load_disease_rows()
    row = safety.get_info_record(rows, class_name)
    if row is None:
        empty_state("◌", "No sourced disease record", "There is no matching source-linked disease description in disease_information.csv.")
        return

    verified = safety.is_verified(row)
    badge_cls = "status-verified" if verified else "status-draft"
    badge_text = "REVIEWED" if verified else "UNVERIFIED DRAFT"
    st.markdown(
        f'<div class="panel"><div style="display:flex;justify-content:space-between;gap:.7rem;flex-wrap:wrap">'
        f'<div class="panel-label">DISEASE REFERENCE</div><span class="status-badge {badge_cls}">{badge_text}</span></div>'
        f'<div class="panel-heading">{safe_text(pretty(class_name))}</div>'
        f'<div class="panel-copy">{safe_text(row.get("description", ""))}</div></div>',
        unsafe_allow_html=True,
    )
    fields = [("Symptoms", "symptoms"), ("Possible causes", "causes"), ("Prevention / general management", "prevention")]
    present = [(label, row.get(key, "").strip()) for label, key in fields if row.get(key, "").strip()]
    if present:
        if compact:
            for label, value in present:
                with st.expander(label, expanded=False):
                    st.write(value)
        else:
            cols = st.columns(len(present))
            for col, (label, value) in zip(cols, present):
                with col:
                    st.markdown(f'<div class="panel"><div class="panel-label">{safe_text(label)}</div><div class="panel-copy">{safe_text(value)}</div></div>', unsafe_allow_html=True)
    source_name = row.get("source_name", "").strip()
    source_url = row.get("source_url", "").strip()
    if source_name:
        st.caption(f"Source: {source_name}")
    if valid_source_url(source_url):
        st.markdown(f"[Open source reference ↗]({source_url})")
    if row.get("retrieved_date"):
        st.caption(f"Source recorded: {row['retrieved_date']}")
    if not verified:
        st.warning("This record is marked unverified in the project CSV. Treat it as background information, not a confirmed diagnosis.")


def render_prediction_rows(predictions: list[dict[str, Any]]) -> None:
    for item in predictions:
        score = min(100.0, max(0.0, float(item["score"])))
        st.markdown(
            f'<div class="pred-row"><div class="pred-rank">0{int(item["rank"])}</div>'
            f'<div class="pred-name">{safe_text(pretty(item["class_name"]))}</div>'
            f'<div class="pred-score">{score:.2f}</div>'
            f'<div class="pred-track"><div class="pred-fill" style="width:{score:.2f}%"></div></div></div>',
            unsafe_allow_html=True,
        )


# -----------------------------------------------------------------------------
# Treatment explorer — intentionally based on the real CSV contents
# -----------------------------------------------------------------------------
def treatment_audit(rows: list[dict[str, str]]) -> dict[str, int]:
    verified = [row for row in rows if safety.is_verified(row)]
    drafts = [row for row in rows if not safety.is_verified(row)]
    types = {str(row.get("treatment_type", "")).strip().lower() for row in rows}
    return {
        "total": len(rows),
        "verified": len(verified),
        "drafts": len(drafts),
        "chemical_biological": sum(1 for row in rows if str(row.get("treatment_type", "")).strip().lower() in {"chemical", "biological"}),
    }


def render_treatment_record(row: dict[str, str], verified: bool) -> None:
    class_name = row.get("class_name", "")
    crop = crop_of(class_name)
    status_class = "status-verified" if verified else "status-draft"
    status_label = "REVIEWED" if verified else "UNVERIFIED DRAFT"
    kind = row.get("treatment_type", "Unspecified").strip().title()
    name = row.get("name", "Source-linked management note").strip()
    guidance = row.get("application_method", "").strip()
    mechanism = row.get("how_it_works", "").strip()
    note = row.get("safety_precautions", "").strip()
    source_name = row.get("source_name", "Source not recorded").strip()
    source_url = row.get("source_url", "").strip()
    region_note = row.get("region_country", "").strip()

    # Do not render pesticide application or label instructions from unverified
    # chemical drafts. Their existence is visible for audit, not for use.
    chemical_draft = kind.casefold() == "chemical" and not verified
    if chemical_draft:
        guidance = ""
    fact_fields = [
        ("Crop", "approved_crop"),
        ("Target disease", "approved_disease"),
        ("Active ingredient", "active_ingredient"),
        ("Label dosage", "label_dosage"),
        ("Pre-harvest interval", "pre_harvest_interval"),
    ]
    fact_html_parts = []
    for label, field in fact_fields:
        value = str(row.get(field, "")).strip()
        if value and not (chemical_draft and field in {"active_ingredient", "label_dosage", "pre_harvest_interval"}):
            fact_html_parts.append(
                f'<div class="record-fact"><div class="record-fact-label">{safe_text(label)}</div>'
                f'<div class="record-fact-value">{safe_text(value)}</div></div>'
            )
    fact_html = f'<div class="record-facts">{"".join(fact_html_parts)}</div>' if fact_html_parts else ""
    render_html_block(
        f"""
        <article class="treatment-record">
          <div class="treatment-record-head">
            <div>
              <div class="panel-label">{safe_text(crop)} · {safe_text(kind.upper())}</div>
              <div class="treatment-record-title">{safe_text(name)}</div>
              <div class="treatment-record-meta">{safe_text(pretty(class_name))}</div>
            </div>
            <span class="status-badge {status_class}">{status_label}</span>
          </div>
          <div class="treatment-record-body">
            <div>
              <div class="record-section-title">{('Source description' if verified else 'Guidance text from source')}</div>
              <div class="record-text">{safe_text(guidance or mechanism or 'No detailed management text is recorded for this row.')}</div>
              {f'<div class="record-section-title" style="margin-top:.8rem">Context</div><div class="record-text">{safe_text(mechanism)}</div>' if guidance and mechanism else ''}
              {fact_html}
            </div>
            <div class="record-source">
              <div class="record-section-title">Evidence & applicability</div>
              <div class="record-text"><b>{safe_text(source_name)}</b></div>
              {f'<div style="margin-top:.55rem"><a href="{safe_text(source_url)}" target="_blank" rel="noopener noreferrer" style="color:#d8ff43;text-decoration:none;font-size:.78rem;font-weight:700">Open original source ↗</a></div>' if valid_source_url(source_url) else '<div class="record-text">No valid HTTPS source link recorded.</div>'}
              {f'<div class="record-text" style="margin-top:.65rem">Region note: {safe_text(region_note)}</div>' if region_note else ''}
              {f'<div class="record-text" style="margin-top:.65rem">Safety note: {safe_text(note)}</div>' if note else ''}
              {f'<div class="record-text" style="margin-top:.65rem;color:#ffd28a">Chemical instructions are hidden until the record is reviewed and complete.</div>' if chemical_draft else ''}
              {f'<div class="record-text" style="margin-top:.65rem">Recorded: {safe_text(row.get("retrieved_date", "Not recorded"))}</div>' if row.get("retrieved_date") else ''}
            </div>
          </div>
        </article>
        """,
    )
    if not verified:
        st.caption("Research note only — this entry is not independently reviewed and must not be treated as a treatment recommendation.")


def render_treatment_guide(preselected_class: str = "") -> None:
    page_header(
        "FIELD KNOWLEDGE / TREATMENT EXPLORER",
        "Treatment & management records",
        "Explore what is actually recorded in the project database. Every item keeps its source and verification status visible.",
    )
    rows = load_treatment_rows()
    audit = treatment_audit(rows)
    metric_tiles([
        (str(audit["total"]), "Source-linked records", "lime"),
        (str(audit["verified"]), "Marked reviewed", ""),
        (str(audit["drafts"]), "Unverified drafts", ""),
        (str(audit["chemical_biological"]), "Chemical / biological records", ""),
    ])

    if audit["drafts"]:
        st.markdown(
            f'<div class="data-alert"><strong>DATA TRANSPARENCY</strong><br>'
            f'{audit["drafts"]} of {audit["total"]} records are currently unverified. '
            'They are shown as source notes for research review, not as confirmed treatment recommendations. '
            'The interface will not invent missing dosage, active ingredient or pre-harvest interval information.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown('<div class="good-alert">All displayed source records meet the project verification rule. This does not independently establish local regulatory approval.</div>', unsafe_allow_html=True)

    if not rows:
        empty_state("⌁", "No treatment data found", "The treatment_database.csv file contains no records. Add source-backed rows to this CSV to populate the explorer.")
        return

    # Filter options derive from the saved 38-class model mapping. This matters
    # because some healthy classes have no treatment row: selecting one must show
    # an honest "no database record" state, not all treatments for that crop.
    available_classes = sorted(load_classes())
    available_crops = crop_names(available_classes)
    type_values = sorted({row.get("treatment_type", "Unspecified").strip().title() for row in rows if row.get("treatment_type", "").strip()})

    st.markdown('<div class="panel"><div class="panel-label">REFINE THE DATABASE</div><div class="panel-heading">Find records by plant and disease</div><div class="panel-copy">Filters use the values stored in treatment_database.csv. Region notes are displayed as written; they are not treated as regulatory approval.</div></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1.35, 1])
    with c1:
        selected_crop = st.selectbox("Plant category", ["All plants"] + available_crops, key="treatment_crop")
    crop_classes = [name for name in available_classes if selected_crop == "All plants" or crop_of(name) == selected_crop]
    with c2:
        preferred = st.session_state.get("treat_class", "") or preselected_class
        disease_options = ["All diseases"] + crop_classes
        disease_widget_key = f"treatment_disease_{selected_crop}"
        saved_selection = st.session_state.get(disease_widget_key, "")
        initial = saved_selection if saved_selection in disease_options else (preferred if preferred in crop_classes else "All diseases")
        disease_selected = st.selectbox(
            "Disease / model class",
            disease_options,
            index=disease_options.index(initial) if initial in disease_options else 0,
            format_func=lambda x: "All diseases" if x == "All diseases" else pretty(x),
            key=disease_widget_key,
        )
        st.session_state.treat_class = "" if disease_selected == "All diseases" else disease_selected
    with c3:
        type_selected = st.selectbox("Record type", ["All types"] + type_values, key="treatment_type")

    c4, c5 = st.columns([1, 2])
    with c4:
        status_selected = st.selectbox("Review status", ["All records", "Unverified drafts", "Reviewed records"], key="treatment_status")
    with c5:
        query = st.text_input("Search records", placeholder="Search management notes, sources or crop…", key="treatment_search")

    filtered: list[dict[str, str]] = []
    for row in rows:
        class_name = row.get("class_name", "").strip()
        kind = row.get("treatment_type", "Unspecified").strip().title()
        verified = safety.is_verified(row)
        haystack = " ".join(str(row.get(k, "")) for k in ("name", "application_method", "how_it_works", "source_name", "approved_crop", "approved_disease", "region_country", "class_name")).casefold()
        if selected_crop != "All plants" and crop_of(class_name) != selected_crop:
            continue
        if disease_selected != "All diseases" and class_name != disease_selected:
            continue
        if type_selected != "All types" and kind != type_selected:
            continue
        if status_selected == "Unverified drafts" and verified:
            continue
        if status_selected == "Reviewed records" and not verified:
            continue
        if query.strip() and query.strip().casefold() not in haystack:
            continue
        filtered.append(row)

    left, right = st.columns([1, 1])
    with left:
        st.caption(f"Showing **{len(filtered)}** of **{len(rows)}** source-linked records")
    with right:
        st.caption("Region selected in sidebar: " + st.session_state.region)

    # Verified rows are further constrained by the existing safety module.
    # Cultural and biological reviewed items can be shown after is_verified;
    # chemical items are displayed only if the safety module's complete-label
    # and region gate includes them in usable_treatments.
    all_verified_chemical_ok: set[str] = set()
    for class_name in {r.get("class_name", "") for r in filtered}:
        usable = safety.usable_treatments(rows, class_name, st.session_state.region)
        for item in usable.get("chemical", []):
            all_verified_chemical_ok.add(item.get("source_url", ""))

    shown = 0
    for row in filtered:
        verified = safety.is_verified(row)
        kind = row.get("treatment_type", "").strip().lower()
        if verified and kind == "chemical" and row.get("source_url", "") not in all_verified_chemical_ok:
            continue
        render_treatment_record(row, verified)
        shown += 1

    if shown == 0:
        if status_selected == "Reviewed records":
            empty_state("◇", "No reviewed records match", "There are no records meeting the current review, filter and safety conditions. The source database may contain draft notes, but they are not reviewed recommendations.")
        else:
            empty_state("⌕", "No matching records", "Try another plant, disease, record type or search term. If the class has no treatment row, this is a database coverage gap rather than a prediction error.")

    st.markdown('<div class="panel-soft"><div class="panel-label">HOW TO READ THIS PAGE</div><div class="panel-copy">A source link means a reference was recorded. It does not mean the source was independently validated for the selected region. A reviewed flag is taken from the CSV and source URL rule. Chemical records additionally pass the existing complete-label and region checks before being displayed as usable chemical information.</div></div>', unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Sidebar navigation and brand
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="brand-lockup">
          <div class="brand-symbol">✦</div>
          <div><div class="brand-name">PlantCare AI</div><div class="brand-sub">Botanical intelligence</div></div>
        </div>
        <div class="side-note">A research interface for leaf-image classification, evidence review and transparent model limitations.</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
    st.radio(
        "Workspace",
        PAGES,
        key="page",
        format_func=lambda value: {
            "Overview": "◈   Overview",
            "Analyse leaf": "⌗   Analyse leaf",
            "Disease library": "▤   Disease library",
            "Treatment guide": "⚗   Treatment guide",
            "History": "◷   History",
            "Research": "⌘   Research",
        }[value],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("<div class='panel-label'>LOCATION CONTEXT</div>", unsafe_allow_html=True)
    st.selectbox("Country / region", ["India", "Not selected"], key="region")
    st.divider()
    st.markdown("<div class='panel-label'>MODEL STATUS</div>", unsafe_allow_html=True)
    st.markdown("<div class='status-pill'><span class='pulse-dot'></span>DeiT-Small · local checkpoint</div>", unsafe_allow_html=True)
    st.caption("38 PlantVillage classes · Session-only history")
    st.markdown("<div class='side-note'>Predictions are research outputs. They are not confirmed diagnoses or a substitute for local agricultural expertise.</div>", unsafe_allow_html=True)

page = st.session_state.page


# -----------------------------------------------------------------------------
# PAGE 1 — Overview
# -----------------------------------------------------------------------------
if page == "Overview":
    st.markdown(
        """
        <section class="hero-wrap">
          <div class="hero-grid">
            <div>
              <div class="hero-eyebrow">✦ AI for plant health research</div>
              <div class="hero-title">Read the signals<br>in <em>every leaf.</em></div>
              <div class="hero-copy">Explore leaf-image classification with a Vision Transformer, inspect model outputs and trace every information record back to its source.</div>
              <div class="hero-actions"><span class="status-pill">38 trained classes</span><span class="status-pill">Evidence-aware interface</span></div>
            </div>
            <div class="hero-art">
              <div class="leaf-orbit"></div>
              <svg class="leaf-graphic" viewBox="0 0 240 270" fill="none" xmlns="http://www.w3.org/2000/svg" aria-label="Botanical leaf illustration">
                <path d="M119 244C43 197 25 112 91 38C117 9 163 10 202 18C207 68 198 116 170 157C151 185 131 215 119 244Z" fill="url(#leafFill)" stroke="#D8FF43" stroke-width="2.6"/>
                <path d="M119 244C127 166 151 95 199 22" stroke="#D8FF43" stroke-width="2.5" stroke-linecap="round"/>
                <path d="M139 178L82 128M155 139L110 92M169 103L140 65M116 211L65 177" stroke="#B7E969" stroke-width="2" stroke-linecap="round"/>
                <defs><linearGradient id="leafFill" x1="42" y1="28" x2="202" y2="245" gradientUnits="userSpaceOnUse"><stop stop-color="#D8FF43" stop-opacity=".88"/><stop offset=".52" stop-color="#4F9C39"/><stop offset="1" stop-color="#123F25"/></linearGradient></defs>
              </svg>
              <div class="scan-tag">FIELD SIGNAL / 01<span>leaf pattern workspace</span></div>
            </div>
          </div>
          <div class="hero-foot"><span style="color:#d8ff43">●</span><b>Research prototype</b><span>Designed for transparent exploration — not automated agricultural diagnosis.</span></div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    section_heading("Explore the workspace", "Four tools. One evidence-aware plant health workflow.")
    st.markdown(
        """
        <div class="feature-grid">
          <div class="feature-card"><div class="feature-icon">⌗</div><div class="feature-title">Leaf analysis</div><div class="feature-copy">Upload a leaf image and inspect DeiT-Small model outputs with image-quality context.</div></div>
          <div class="feature-card"><div class="feature-icon">▤</div><div class="feature-title">Disease reference</div><div class="feature-copy">Browse 38 model classes, source-linked descriptions, symptoms and prevention notes.</div></div>
          <div class="feature-card"><div class="feature-icon">⚗</div><div class="feature-title">Treatment records</div><div class="feature-copy">Explore original source-linked management notes with explicit review status.</div></div>
          <div class="feature-card"><div class="feature-icon">⌘</div><div class="feature-title">Research desk</div><div class="feature-copy">Understand the model, datasets, field-shift limitations and research context.</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    section_heading("A simple three-step workflow", "A clear path from an uploaded image to a cautious, evidence-aware review.")
    st.markdown(
        """
        <div class="feature-grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
          <div class="feature-card"><div class="kicker">STEP 01</div><div class="feature-title" style="margin-top:.65rem">Select the plant</div><div class="feature-copy">Choose the plant category visible in your image. The selection filters model classes; it does not verify plant identity.</div></div>
          <div class="feature-card"><div class="kicker">STEP 02</div><div class="feature-title" style="margin-top:.65rem">Capture the leaf</div><div class="feature-copy">Upload a clear JPG or PNG image with the leaf in focus and reasonable lighting.</div></div>
          <div class="feature-card"><div class="kicker">STEP 03</div><div class="feature-title" style="margin-top:.65rem">Review the evidence</div><div class="feature-copy">Compare scores, check mismatch warnings and read the source status before making decisions.</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    try:
        classes = load_classes()
        crops = crop_names(classes)
        section_heading("Plant categories in this model", f"{len(crops)} plant categories · {len(classes)} class labels")
        st.markdown("".join(f'<span class="status-pill" style="margin:.22rem">{safe_text(crop)}</span>' for crop in crops), unsafe_allow_html=True)
    except Exception as exc:
        st.warning(f"Could not load the class mapping: {exc}")

    st.markdown('<div class="data-alert"><strong>IMPORTANT RESEARCH LIMITATION</strong><br>The model was trained on PlantVillage-style images. Its performance on field-style images is substantially lower in the external PlantDoc evaluation. A high softmax score does not confirm that a prediction is correct.</div>', unsafe_allow_html=True)
    st.button("Start leaf analysis  →", type="primary", use_container_width=True, key="home_start_analysis", on_click=nav_to, args=("Analyse leaf",))


# -----------------------------------------------------------------------------
# PAGE 2 — Analyse leaf
# -----------------------------------------------------------------------------
elif page == "Analyse leaf":
    page_header("IMAGE INTELLIGENCE / DEIT-SMALL", "Analyse a leaf", "Upload an image, select the plant category and review the model output. The model checkpoint and preprocessing are unchanged.")
    try:
        classes = load_classes()
        crops = crop_names(classes)
    except Exception as exc:
        st.error(f"The class mapping could not be loaded: {exc}")
        st.stop()

    left, right = st.columns([.92, 1.08], gap="large")
    with left:
        st.markdown('<div class="panel-label">01 / SELECT PLANT</div><div class="panel-heading">What plant is in the photo?</div>', unsafe_allow_html=True)
        selected_crop = st.selectbox("Plant category", crops, index=None, placeholder="Choose a plant…", key="analysis_crop")
        st.markdown('<div class="panel-label" style="margin-top:1.2rem">02 / ADD IMAGE</div><div class="panel-heading">Capture the leaf clearly</div><div class="panel-copy">JPG or PNG · maximum 10 MB · image validation runs before inference.</div>', unsafe_allow_html=True)
        upload = st.file_uploader("Drop a leaf photo here or browse files", type=["jpg", "jpeg", "png"], key=f"analysis_upload_{st.session_state.upload_key}")
        image = None
        quality = None
        if upload is not None:
            try:
                image = safety.prepare_image(upload.getvalue())
                quality = safety.assess_image(image)
                st.image(image, caption="Uploaded leaf image", use_container_width=True)
                qa, qb, qc = st.columns(3)
                qa.metric("Width", f"{quality['width']} px")
                qb.metric("Height", f"{quality['height']} px")
                qc.metric("Brightness", f"{quality['brightness']:.0f}/255")
                for warning in quality.get("warnings", []):
                    st.warning(warning)
                with st.expander("Image quality diagnostics"):
                    st.write(f"Sharpness measurement: {quality['sharpness']:.2f}")
                    st.write(f"Plant-coloured pixel share: {quality['plant_share']:.3f}")
                    st.caption("These heuristic measurements are not a validated leaf detector and do not establish image suitability.")
            except Exception as exc:
                st.error(f"Image validation failed: {exc}")
                image = None
        st.markdown('<div class="panel-copy">Tip: keep one leaf prominent in the frame. Avoid heavy shadows, blur and backgrounds that obscure leaf detail.</div>', unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        with b1:
            analyse = st.button("✦ Analyse leaf", type="primary", disabled=(image is None or selected_crop is None), use_container_width=True)
        with b2:
            if st.button("Reset workspace", use_container_width=True):
                st.session_state.latest = None
                st.session_state.show_result_details = False
                st.session_state.upload_key += 1
                st.rerun()
        if analyse and image is not None and selected_crop:
            store_analysis(image, upload.name, selected_crop, quality or {})

    with right:
        st.markdown('<div class="panel-label">03 / MODEL OUTPUT</div><div class="panel-heading">Prediction workspace</div>', unsafe_allow_html=True)
        result = st.session_state.latest
        if result is None:
            empty_state("⌗", "Waiting for a leaf image", "Select a plant, upload a photo and run the analysis. Your output will appear here.")
            st.markdown('<div class="panel" style="margin-top:1rem"><div class="panel-label">MODEL NOTE</div><div class="panel-heading">What this model can — and cannot — tell you</div><div class="panel-copy">The classifier selects among 38 PlantVillage classes. It does not independently verify plant identity, diagnose the complete plant or guarantee field performance.</div></div>', unsafe_allow_html=True)
        else:
            all_top = result["overall"]
            crop_top = result["predictions"]
            unrestricted = all_top[0]
            conditional_top = crop_top[0]
            predicted_crop = crop_of(unrestricted["class_name"])
            mismatch = predicted_crop.casefold() != result["crop"].casefold()
            st.markdown(
                f'<div class="result-hero"><div class="result-label">TOP CLASS WITHIN SELECTED PLANT</div>'
                f'<div class="result-name">{safe_text(pretty(conditional_top["class_name"]))}</div>'
                f'<div class="result-score">{conditional_top["score"]:.2f}<span style="font-size:.7rem;color:#a6b99e;font-weight:600"> / conditional softmax score</span></div>'
                f'<div class="panel-copy" style="margin-top:.55rem">Selected category: {safe_text(result["crop"])}</div></div>',
                unsafe_allow_html=True,
            )
            if mismatch:
                st.error(f"Plant-category mismatch: the highest unrestricted class belongs to {predicted_crop}, while you selected {result['crop']}. Disease-specific information is blocked until the plant category is checked.")
            else:
                st.warning("The top unrestricted model class belongs to the selected plant category. This agreement does not confirm the plant or disease identity.")

            band = safety.score_band(conditional_top["score"])
            st.info(f"**{band['title']}** — {band['text']}")
            section_heading("All-class model output", "Top classes using the original model softmax scores")
            render_prediction_rows(all_top)
            section_heading("Selected-plant comparison", "Scores renormalized only across labels belonging to the selected plant; not calibrated correctness probabilities")
            render_prediction_rows(crop_top)
            st.markdown('<div class="data-alert"><strong>FIELD-SHIFT CAUTION</strong><br>The external PlantDoc evaluation showed substantially lower performance than the PlantVillage in-domain evaluation. A high score must not be interpreted as a probability that the diagnosis is correct.</div>', unsafe_allow_html=True)
            if "healthy" in conditional_top["class_name"].casefold():
                st.info("A model label of healthy does not guarantee that the complete plant is disease-free.")
            if result.get("quality", {}).get("warnings"):
                with st.expander("Image-quality warnings", expanded=True):
                    for warning in result["quality"]["warnings"]:
                        st.write("• " + warning)
            st.caption(f"Analysed {result['time']} · File: {result['filename']}")
            if not mismatch:
                c1, c2 = st.columns(2)
                with c1:
                    st.button("Open disease reference", use_container_width=True, on_click=nav_to, args=("Disease library",))
                with c2:
                    st.button("Open treatment guide", type="primary", use_container_width=True, on_click=nav_to, args=("Treatment guide", conditional_top["class_name"]))
            else:
                st.button("Disease and treatment details blocked", disabled=True, use_container_width=True, help="Resolve the plant-category mismatch and analyse again.")


# -----------------------------------------------------------------------------
# PAGE 3 — Disease library
# -----------------------------------------------------------------------------
elif page == "Disease library":
    page_header("REFERENCE LIBRARY / 38 CLASSES", "Disease library", "Browse the disease and healthy classes represented by the saved model mapping. Every record retains its source and verification status.")
    try:
        classes = load_classes()
        crops = crop_names(classes)
        c1, c2 = st.columns([1, 1.5])
        with c1:
            crop_filter = st.selectbox("Plant category", ["All plants"] + crops, key="library_crop")
        with c2:
            query = st.text_input("Search by plant or class", placeholder="Try tomato, rust, blight, healthy…", key="library_query")
        status = st.selectbox("Information status", ["All records", "Reviewed", "Unverified"], key="library_status")
        filtered_classes = [name for name in classes if (crop_filter == "All plants" or crop_of(name) == crop_filter) and query.casefold() in pretty(name).casefold()]
        disease_rows = load_disease_rows()
        visible = []
        for class_name in filtered_classes:
            row = safety.get_info_record(disease_rows, class_name)
            verified = safety.is_verified(row) if row else False
            if status == "Reviewed" and not verified:
                continue
            if status == "Unverified" and (row is None or verified):
                continue
            visible.append((class_name, row, verified))
        st.caption(f"Showing {len(visible)} of {len(classes)} model classes")
        if not visible:
            empty_state("⌕", "No matching disease class", "Change the plant, search text or information-status filter.")
        else:
            for class_name, row, verified in visible:
                status_cls = "status-verified" if verified else "status-draft"
                status_text = "REVIEWED" if verified else ("UNVERIFIED" if row else "NO SOURCE RECORD")
                description = row.get("description", "No sourced description is available.") if row else "No sourced description is available for this model class."
                with st.expander(f"🌿  {pretty(class_name)}"):
                    st.markdown(f'<div style="display:flex;gap:.5rem;flex-wrap:wrap;margin-bottom:.7rem"><span class="status-badge {status_cls}">{status_text}</span><span class="status-badge status-info">{safe_text(crop_of(class_name))}</span></div>', unsafe_allow_html=True)
                    st.write(description)
                    if row:
                        for label, key in [("Symptoms", "symptoms"), ("Possible causes", "causes"), ("Prevention / general management", "prevention")]:
                            value = row.get(key, "").strip()
                            if value:
                                st.markdown(f"**{label}**")
                                st.write(value)
                        if row.get("source_name"):
                            st.caption(f"Source: {row['source_name']}")
                        if valid_source_url(row.get("source_url", "")):
                            st.markdown(f"[Open source reference ↗]({row['source_url']})")
                        if not verified:
                            st.warning("This record is not marked as reviewed in the database.")
                    else:
                        st.info("This model class has no matching source-linked disease-information row.")
    except Exception as exc:
        st.error(f"Disease library could not be loaded: {exc}")


# -----------------------------------------------------------------------------
# PAGE 4 — Treatment guide
# -----------------------------------------------------------------------------
elif page == "Treatment guide":
    render_treatment_guide(st.session_state.get("treat_class", ""))


# -----------------------------------------------------------------------------
# PAGE 5 — History
# -----------------------------------------------------------------------------
elif page == "History":
    page_header("SESSION LOG / RECENT ANALYSES", "Prediction history", "Review analyses captured in this Streamlit session. This page does not store images or results in a permanent database.")
    history = st.session_state.history
    total = len(history)
    plants = len({item.get("crop", "") for item in history})
    high_scores = sum(1 for item in history if item.get("predictions") and item["predictions"][0]["score"] >= 80)
    metric_tiles([(str(total), "Analyses this session", "lime"), (str(plants), "Plant categories", ""), (str(high_scores), "Top conditional scores ≥ 80", ""), ("25", "Maximum saved entries", "")])
    if st.button("Clear session history", use_container_width=False, disabled=(not history)):
        st.session_state.history = []
        st.session_state.latest = None
        st.session_state.show_result_details = False
        st.rerun()
    if not history:
        empty_state("◷", "No analyses yet", "Your completed leaf analyses will appear here for this session. They may disappear when the session or server restarts.")
    else:
        for idx, entry in enumerate(reversed(history), 1):
            with st.expander(f"{idx:02d}  ·  {entry['filename']}  ·  {entry['time']}"):
                left, right = st.columns([.75, 1.25])
                with left:
                    st.image(entry["thumb"], use_container_width=True)
                with right:
                    st.markdown(f"**Selected plant:** {entry['crop']}")
                    st.markdown(f"**Selected-plant top class:** {pretty(entry['predictions'][0]['class_name'])}")
                    st.markdown(f"**Conditional softmax score:** {entry['predictions'][0]['score']:.2f}")
                    st.markdown(f"**Unrestricted top class:** {pretty(entry['overall'][0]['class_name'])}")
                    st.caption("Scores are model outputs, not calibrated probabilities of correctness.")
                    st.button("Open this class in treatment guide", key=f"history_treat_{idx}", on_click=nav_to, args=("Treatment guide", entry["predictions"][0]["class_name"]))
    st.caption("History exists only in Streamlit session memory. It is not a permanent user record.")


# -----------------------------------------------------------------------------
# PAGE 6 — Research
# -----------------------------------------------------------------------------
elif page == "Research":
    page_header("MODEL NOTEBOOK / RESEARCH CONTEXT", "About the research", "An evidence-aware interface for evaluating a PlantVillage-trained Vision Transformer under field-style distribution shift.")
    st.markdown('<div class="panel"><div class="panel-label">MODEL ARCHITECTURE</div><div class="panel-heading">DeiT-Small Vision Transformer</div><div class="panel-copy">The application loads the existing fine-tuned checkpoint through modules/prediction.py. It does not retrain, alter or replace the model weights.</div></div>', unsafe_allow_html=True)
    metric_tiles([("38", "PlantVillage model classes", "lime"), ("DeiT-S", "Vision Transformer", ""), ("PlantVillage", "Training / in-domain dataset", ""), ("PlantDoc", "External field-style dataset", "")])
    section_heading("Research methodology", "What this application represents")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="panel"><div class="panel-label">IN-DOMAIN</div><div class="panel-heading">PlantVillage</div><div class="panel-copy">The model was trained and evaluated using PlantVillage categories. Controlled image conditions can yield strong in-domain results, but do not guarantee field reliability.</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="panel"><div class="panel-label">EXTERNAL EVALUATION</div><div class="panel-heading">PlantDoc</div><div class="panel-copy">PlantDoc provides field-style images and a domain-shift challenge. The external results in this project were substantially lower than PlantVillage results.</div></div>', unsafe_allow_html=True)
    section_heading("Model limitations", "Read these before interpreting a prediction")
    limitations = [
        "The model predicts only the 38 classes in the saved class mapping.",
        "The application does not independently identify the plant species.",
        "Selected-plant scores are conditional softmax scores across labels for the chosen crop, not calibrated correctness probabilities.",
        "Softmax scores do not establish diagnostic certainty.",
        "Performance under field-style distribution shift is poor in the current external evaluation.",
        "Image-quality measurements are heuristics, not a validated leaf detector.",
        "Disease and treatment content may be unverified source notes.",
        "A source URL does not itself establish that guidance applies to a particular location or product label.",
        "This research prototype is not a substitute for a qualified agricultural expert.",
    ]
    for item in limitations:
        st.markdown(f"- {item}")
    st.markdown('<div class="data-alert"><strong>RESEARCH DISCLAIMER</strong><br>Application outputs are model predictions for research and educational exploration. Verify symptoms with a qualified local agricultural expert. Do not select or apply a pesticide based only on this model.</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-soft"><div class="panel-label">PRIVACY & SESSION DESIGN</div><div class="panel-copy">Original uploaded images are processed for inference and are not intentionally written to a permanent application database by this app. Thumbnails and results are held in Streamlit session memory and may disappear when the session or server restarts.</div></div>', unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Footer
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div style="border-top:1px solid rgba(206,242,190,.12);margin-top:2rem;padding:1.1rem .2rem .2rem;display:flex;justify-content:space-between;gap:.7rem;flex-wrap:wrap;color:#718875;font-size:.7rem">
      <span><b style="color:#d8ff43">✦ PlantCare AI</b> · Botanical intelligence research prototype</span>
      <span>DeiT-Small · PlantVillage classes · Evidence-aware outputs</span>
    </div>
    """,
    unsafe_allow_html=True,
)
