"""PlantCare AI — premium, responsive Streamlit research prototype."""
from __future__ import annotations
import html
import sys
from datetime import datetime
from pathlib import Path
from typing import Any
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

st.set_page_config(page_title="PlantCare AI | Leaf Intelligence", page_icon="🌿", layout="wide", initial_sidebar_state="expanded")

REQUIRED = [
    APP_DIR / "modules/prediction.py", APP_DIR / "modules/safety.py",
    APP_DIR / "models/deit_seed0.pt", APP_DIR / "models/pv_classes_recovered.json",
    APP_DIR / "data/disease_information.csv", APP_DIR / "data/treatment_database.csv",
]
missing = [str(p.relative_to(APP_DIR)) for p in REQUIRED if not p.is_file()]
if missing:
    st.error("Required project files are missing:")
    for item in missing: st.code(item)
    st.info("Check that the original models/, modules/, and data/ files are committed to GitHub.")
    st.stop()

try:
    from modules import prediction, safety
except Exception as exc:
    st.error("Could not import the prediction and safety modules.")
    st.exception(exc)
    st.stop()

DISEASE_CSV = APP_DIR / "data/disease_information.csv"
TREATMENT_CSV = APP_DIR / "data/treatment_database.csv"
MAX_HISTORY = 25

# Premium botanical design system. Streamlit's native sidebar remains the
# responsive navigation drawer on narrow screens.
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
:root{--forest:#103D2B;--forest2:#18583C;--green:#287A4C;--leaf:#83B982;--canvas:#F5F7F2;--ink:#172B22;--muted:#718078;--line:#E2E9E0;--amber:#FFF6E3;--shadow:0 12px 34px rgba(16,61,43,.07)}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}
.stApp{background:radial-gradient(circle at 92% 1%,rgba(131,185,130,.14),transparent 25rem),linear-gradient(180deg,#FAFBF8 0%,var(--canvas) 100%)}
.block-container{max-width:1450px;padding:1.4rem 2.15rem 3rem}
h1,h2,h3,h4{font-family:'Manrope',sans-serif;color:var(--forest);letter-spacing:-.035em}h1{font-weight:800}h2{font-weight:800;margin-top:1.2rem}h3{font-weight:750}p{line-height:1.65}
section[data-testid="stSidebar"]{background:linear-gradient(165deg,#0B3022 0%,#103D2B 57%,#1C6041 100%);border-right:1px solid rgba(255,255,255,.08);min-width:255px}
section[data-testid="stSidebar"]>div{padding:1.2rem 1rem 1.5rem}section[data-testid="stSidebar"] *{color:#F4FAF4}section[data-testid="stSidebar"] hr{border-color:rgba(235,248,237,.17)}
section[data-testid="stSidebar"] [data-testid="stRadio"]>div{gap:.32rem}section[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:.62rem .76rem;border-radius:12px;font-weight:650;min-height:2.55rem}section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:rgba(255,255,255,.11)}section[data-testid="stSidebar"] [data-testid="stRadio"] label p{font-size:.94rem!important;margin:0}
.brand{padding:8px 0 18px}.brand-icon{font-size:2rem;line-height:1.1}.brand-name{font:800 1.45rem 'Manrope',sans-serif;margin-top:8px}.brand-sub{color:#C5DFCF;font-size:.82rem;margin-top:4px}
.topline{display:flex;justify-content:space-between;align-items:center;gap:1rem;margin:.05rem 0 1.2rem}.topline-brand{font:800 .9rem 'Manrope',sans-serif;color:var(--forest);letter-spacing:.06em}.topline-meta{font-size:.8rem;color:var(--muted)}
.kicker{color:var(--green);font-size:.7rem;font-weight:800;letter-spacing:.15em;text-transform:uppercase;margin:0 0 .35rem}.page-title{font:800 clamp(1.65rem,3vw,2.25rem)/1.15 'Manrope',sans-serif;color:var(--forest);letter-spacing:-.045em;margin:0 0 .4rem}.page-desc{color:var(--muted);max-width:850px;margin:0 0 1rem}
.hero{position:relative;isolation:isolate;overflow:hidden;border-radius:27px;padding:clamp(1.7rem,4vw,3.1rem);margin:.1rem 0 1.4rem;background:radial-gradient(ellipse at 90% 7%,rgba(170,218,148,.36),transparent 34%),linear-gradient(115deg,#0D3325 0%,#145239 56%,#287B4C 100%);border:1px solid rgba(255,255,255,.12);box-shadow:0 22px 52px rgba(16,61,43,.16);color:white}
.hero:before{content:"";position:absolute;z-index:-1;width:330px;height:330px;right:-100px;top:-180px;border:1px solid rgba(255,255,255,.2);border-radius:50%;box-shadow:0 0 0 34px rgba(255,255,255,.035),0 0 0 72px rgba(255,255,255,.025)}.hero:after{content:"✦";position:absolute;right:9%;bottom:7%;font-size:5rem;color:rgba(230,249,221,.24)}
.hero-eyebrow{color:#BDE2C1;text-transform:uppercase;letter-spacing:.16em;font-size:.72rem;font-weight:800}.hero h1{color:white;font-size:clamp(2.15rem,4.7vw,3.6rem);line-height:1.07;max-width:790px;margin:.65rem 0 .8rem}.hero p{color:#E4F1E5;max-width:750px;font-size:1.02rem;margin:0}
.panel,.metric-card,.result-card,.info-card{background:rgba(255,255,255,.96);border:1px solid var(--line);border-radius:19px;padding:1.15rem 1.25rem;box-shadow:var(--shadow);min-height:100%}.panel{transition:transform .18s ease,box-shadow .18s ease}.panel:hover{transform:translateY(-2px);box-shadow:0 16px 36px rgba(16,61,43,.1)}.panel h3,.info-card h3{font-size:1.04rem;margin:0 0 .45rem;color:var(--forest)}.panel p,.info-card p{margin:0;color:var(--muted)}
.metric-card{padding:.95rem 1rem}.metric-label{font-size:.73rem;color:var(--muted);font-weight:800;letter-spacing:.09em;text-transform:uppercase}.metric-value{font:800 1.5rem 'Manrope',sans-serif;color:var(--forest);margin:.3rem 0}.metric-note{font-size:.78rem;color:var(--muted)}
.result-card{border-color:#C8DEC9;background:linear-gradient(145deg,#fff,#F0F7EF)}.result-label{font-size:.7rem;color:var(--green);font-weight:800;letter-spacing:.12em;text-transform:uppercase}.result-name{font:800 clamp(1.2rem,2.2vw,1.65rem)/1.25 'Manrope',sans-serif;color:var(--forest);margin:.55rem 0;overflow-wrap:anywhere}.result-score{font:800 1.15rem 'Manrope',sans-serif;color:#207444}
.notice,.draft,.verified,.danger-note{border-radius:14px;padding:.9rem 1.02rem;margin:.7rem 0;line-height:1.6;font-size:.9rem}.notice{background:var(--amber);border:1px solid #EEDBAA;color:#705512}.draft{background:#FFF8E8;border:1px solid #EED7A4;color:#654C12}.verified{background:#EDF8F0;border:1px solid #B9DDC4;color:#205D39}.danger-note{background:#FFF0EF;border:1px solid #F0C9C5;color:#8D3028}
.pill{display:inline-block;padding:.25rem .58rem;border-radius:999px;background:#EAF3EA;color:#286342;font-size:.7rem;font-weight:800}.pill-warn{background:#FFF3D8;color:#805D13}.muted{color:var(--muted);font-size:.82rem}
div.stButton>button,div[data-testid="stDownloadButton"] button{border-radius:12px;min-height:2.85rem;padding:.58rem 1.05rem;font-weight:750;border:1px solid #D4E2D5}div.stButton>button[kind="primary"]{background:linear-gradient(110deg,#145239,#287A4C);color:white;border:0;box-shadow:0 7px 18px rgba(23,75,54,.17)}
div[data-testid="stFileUploader"]{background:#fff;border:1.5px dashed #9FBEA5;border-radius:16px;padding:.7rem}div[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:14px;padding:.7rem .85rem}.stExpander{border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.86)}.stAlert{border-radius:14px}div[data-testid="stProgress"]>div{border-radius:99px}
.footer{color:#829086;text-align:center;padding:2rem 0 .65rem;font-size:.79rem;line-height:1.8}
@media(max-width:950px){.block-container{max-width:100%;padding:1rem 1.05rem 2.2rem}section[data-testid="stSidebar"]{min-width:0}}
@media(max-width:680px){.block-container{padding:.65rem .72rem 1.35rem!important;max-width:100%!important}h1{font-size:1.55rem!important;line-height:1.2!important}h2{font-size:1.27rem!important;margin-top:.9rem!important}h3{font-size:1rem!important}p{font-size:.92rem;line-height:1.55}.topline{align-items:flex-start;flex-direction:column;gap:.2rem;margin:.05rem 0 .8rem}.hero{padding:1.35rem 1.05rem!important;border-radius:19px!important;margin:0 0 1rem!important}.hero h1{font-size:clamp(1.85rem,8vw,2.35rem)!important;line-height:1.1!important}.hero p{font-size:.92rem!important}.hero:before{width:175px;height:175px;right:-95px;top:-95px}.hero:after{font-size:2.5rem;right:5%;bottom:4%}.page-title{font-size:1.55rem!important}.page-desc{font-size:.9rem}.panel,.metric-card,.result-card,.info-card{padding:.9rem!important;border-radius:15px!important;min-height:0!important;overflow-wrap:anywhere}.result-name{font-size:1.2rem!important}.notice,.draft,.verified,.danger-note{padding:.74rem!important;font-size:.86rem}div[data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:.55rem!important}div[data-testid="stHorizontalBlock"]>div[data-testid="column"]{flex:1 1 100%!important;width:100%!important;min-width:100%!important}div.stButton>button,div[data-testid="stDownloadButton"] button{width:100%!important;min-height:2.9rem;white-space:normal!important}div[data-testid="stFileUploader"]{padding:.45rem!important}div[data-testid="stMetric"]{padding:.55rem .62rem!important}div[data-testid="stMetricValue"]{font-size:1.12rem!important}div[data-testid="stTabs"] [role="tablist"]{gap:.18rem;overflow-x:auto;flex-wrap:nowrap}div[data-testid="stTabs"] button[role="tab"]{flex:0 0 auto;white-space:nowrap;padding:.4rem .55rem;font-size:.77rem}section[data-testid="stSidebar"]>div{padding:.75rem .65rem}.footer{padding:1.15rem .3rem .4rem;font-size:.73rem}[data-testid="stMarkdownContainer"],[data-testid="stCaptionContainer"]{overflow-wrap:anywhere}img{max-width:100%;height:auto}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}
</style>
""", unsafe_allow_html=True)

# Session state and cached resources.
DEFAULTS: dict[str, Any] = {"page": "Home", "history": [], "latest": None, "region": "India", "show_details": False, "upload_key": 0}
for key, value in DEFAULTS.items():
    if key not in st.session_state: st.session_state[key] = value
PAGES = ["🏡  Home", "🔬  Check a Leaf", "📚  Disease Library", "🧴  Treatment Information", "🕘  History", "🧪  About & Research"]
PAGE_NAMES = {label: label.split("  ", 1)[1] for label in PAGES}
PAGE_LABELS = {name: label for label, name in PAGE_NAMES.items()}
if st.session_state.page not in PAGE_LABELS: st.session_state.page = "Home"

@st.cache_resource(show_spinner="Loading the trained DeiT-Small model…")
def load_model(): return prediction.load_prediction_model()

@st.cache_data(show_spinner=False)
def load_classes(): return list(prediction.load_class_names())

@st.cache_data(show_spinner=False)
def load_disease_rows(): return safety.load_rows(DISEASE_CSV)

@st.cache_data(show_spinner=False)
def load_treatment_rows(): return safety.load_rows(TREATMENT_CSV)

# Reusable presentation and prediction helpers.
def esc(value: Any) -> str: return html.escape(str(value or ""), quote=True)

def crop_of(class_name: str) -> str: return str(class_name).partition("___")[0].replace("_", " ").strip()

def pretty(class_name: str) -> str:
    crop, sep, disease = str(class_name).partition("___")
    return f"{crop.replace('_',' ').strip()} · {disease.replace('_',' ').strip()}" if sep else crop.replace("_", " ").strip()

def get_crops(classes): return sorted({crop_of(name) for name in classes})

def navigate_to(page_name: str) -> None:
    """Keep the sidebar radio in sync with programmatic page navigation."""
    st.session_state.page = page_name
    if "nav_choice" in st.session_state:
        st.session_state.nav_choice = PAGE_LABELS[page_name]

def page_header(kicker, title, description, show_notice=True):
    st.markdown(f'<div class="kicker">{esc(kicker)}</div><div class="page-title">{esc(title)}</div><p class="page-desc">{esc(description)}</p>', unsafe_allow_html=True)
    if show_notice: st.markdown('<div class="notice"><b>Research prototype</b> · Predictions are not confirmed agricultural diagnoses. Verify results with a qualified agricultural expert before taking action.</div>', unsafe_allow_html=True)

def metric_card(label, value, note):
    st.markdown(f'<div class="metric-card"><div class="metric-label">{esc(label)}</div><div class="metric-value">{esc(value)}</div><div class="metric-note">{esc(note)}</div></div>', unsafe_allow_html=True)

def panel(title, body, icon="🌿"):
    st.markdown(f'<div class="panel"><div style="font-size:1.35rem;margin-bottom:.55rem">{icon}</div><h3>{esc(title)}</h3><p>{esc(body)}</p></div>', unsafe_allow_html=True)

def top_predictions(probabilities, class_names, indices=None, limit=3):
    import numpy as np
    values = np.asarray(probabilities, dtype=float).reshape(-1)
    if len(values) != len(class_names): raise ValueError(f"Model returned {len(values)} scores for {len(class_names)} classes.")
    candidates = list(range(len(class_names))) if indices is None else list(indices)
    if not candidates: raise ValueError("No classes found for the selected plant category.")
    ranked = sorted(candidates, key=lambda index: values[index], reverse=True)[:limit]
    return [{"rank": rank, "class_name": class_names[index], "confidence": float(values[index] * 100)} for rank, index in enumerate(ranked, 1)]

def predict(image, selected_crop):
    model, class_names = load_model()
    output = prediction.predict_image(image, model, class_names)
    if not isinstance(output, dict) or "probabilities" not in output: raise ValueError("prediction.py must return a dictionary containing 'probabilities'.")
    probabilities = output["probabilities"]
    overall = top_predictions(probabilities, class_names)
    crop_indices = [i for i, name in enumerate(class_names) if crop_of(name).casefold() == selected_crop.casefold()]
    # Preserve the existing model's softmax values; only filter the class list.
    restricted = top_predictions(probabilities, class_names, crop_indices)
    return restricted, overall

def run_analysis(image, filename, crop, quality):
    try:
        with st.spinner("Analysing leaf image with DeiT-Small…"):
            restricted, overall = predict(image, crop)
        result = {"filename": filename, "crop": crop, "predictions": restricted, "overall": overall, "quality": quality, "time": datetime.now().strftime("%d %b %Y · %I:%M %p")}
        st.session_state.latest = result
        st.session_state.show_details = False
        thumb = image.copy(); thumb.thumbnail((220, 220))
        st.session_state.history.append({"filename": filename, "crop": crop, "predictions": restricted, "overall": overall, "time": result["time"], "thumb": thumb})
        st.session_state.history = st.session_state.history[-MAX_HISTORY:]
        st.success("Analysis completed. Review the warnings and limitations below.")
    except Exception as exc:
        st.error(f"Prediction failed: {exc}")
        with st.expander("Technical error details"): st.exception(exc)

def disease_info(class_name):
    try: row = safety.get_info_record(load_disease_rows(), class_name)
    except Exception as exc: st.error(f"Disease database error: {exc}"); return
    if row is None: st.info("No sourced information record is available for this class."); return
    if safety.is_verified(row): st.markdown('<div class="verified"><b>Reviewed record</b><br>This record is marked verified in the project CSV. This does not guarantee a diagnosis.</div>', unsafe_allow_html=True)
    else: st.markdown('<div class="draft"><b>Unverified information draft</b><br>Treat as background information only. Confirm it with the cited source and a local expert.</div>', unsafe_allow_html=True)
    for label, key in [("Description","description"),("Symptoms","symptoms"),("Possible causes","causes"),("Prevention / general management","prevention")]:
        value = str(row.get(key, "")).strip()
        if value: st.markdown(f"**{label}**"); st.write(value)
    if row.get("source_name"): st.caption(f"Reference: {row['source_name']}")
    if row.get("source_url"): st.markdown(f"[Open source reference]({row['source_url']})")
    if row.get("retrieved_date"): st.caption(f"Source recorded in database: {row['retrieved_date']}")

def render_treatment_row(row):
    st.markdown(f"#### {esc(row.get('name', 'Management information'))}")
    fields = [("Type","treatment_type"),("Active ingredient","active_ingredient"),("How it works","how_it_works"),("Application / management method","application_method"),("Label dosage","label_dosage"),("Pre-harvest interval","pre_harvest_interval"),("Safety precautions","safety_precautions"),("Crop","approved_crop"),("Target","approved_disease"),("Region","region_country")]
    for label, key in fields:
        value = str(row.get(key, "")).strip()
        if value: st.write(f"**{label}:** {value}")
    if row.get("source_name"): st.caption(f"Source: {row['source_name']}")
    if row.get("source_url"): st.markdown(f"[Open source reference]({row['source_url']})")
    if row.get("retrieved_date"): st.caption(f"Recorded: {row['retrieved_date']}")
    st.divider()

def treatment_info(class_name):
    try:
        rows = load_treatment_rows()
        all_rows = safety.get_treatment_records(rows, class_name)
        verified = safety.usable_treatments(rows, class_name, st.session_state.region)
    except Exception as exc: st.error(f"Treatment database error: {exc}"); return
    drafts = [row for row in all_rows if not safety.is_verified(row)]
    verified_total = sum(len(items) for items in verified.values())
    st.markdown('<div class="notice"><b>Safety first</b> · Do not apply a pesticide based only on an AI prediction. Chemical use must be checked against current local registration and the official product label, crop, target, region and safety instructions.</div>', unsafe_allow_html=True)
    if verified_total:
        st.markdown("#### Reviewed management records")
        tabs = st.tabs(["Cultural practices","Biological options","Chemical information"])
        for tab, key, empty in zip(tabs,["cultural","biological","chemical"],["No reviewed cultural practices are available.","No reviewed biological options are available.","No reviewed chemical information is available for this crop and region."]):
            with tab:
                if verified.get(key):
                    for row in verified[key]: render_treatment_row(row)
                else: st.info(empty)
    else: st.info("No treatment records are currently marked verified for this class.")
    if drafts:
        st.markdown("#### Unverified draft management notes")
        st.warning("These are unverified drafts, not confirmed treatment protocols or product/dosage advice.")
        for row in drafts: render_treatment_row(row)
    elif not verified_total: st.info("No sourced treatment records are currently available for this class.")
    if st.session_state.region == "India": st.caption("India selected. This app does not independently verify Indian pesticide registration or product labels.")

def prediction_bar(item):
    score = float(item["confidence"])
    st.progress(min(max(score / 100, 0), 1), text=f"{pretty(item['class_name'])} · {score:.2f} softmax score")

def result_summary(result):
    overall, restricted, chosen = result["overall"], result["predictions"], result["crop"]
    if not overall or not restricted: st.error("The model returned no prediction classes."); return False
    overall_top, crop_top = overall[0], restricted[0]
    predicted_crop = crop_of(overall_top["class_name"])
    mismatch = predicted_crop.casefold() != chosen.casefold()
    if mismatch:
        st.markdown(f'<div class="danger-note"><b>Plant-category mismatch</b><br>You selected <b>{esc(chosen)}</b>, but the highest unrestricted class belongs to <b>{esc(predicted_crop)}</b> ({overall_top["confidence"]:.2f} softmax score). Check the plant selection and image. Disease and treatment information are blocked for this result.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="notice"><b>Category agreement</b><br>The top unrestricted model class belongs to the selected plant. This does not confirm correct plant or disease identification.</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="result-card"><div class="result-label">Top selected-plant class</div><div class="result-name">{esc(pretty(crop_top["class_name"]))}</div><div class="result-score">{crop_top["confidence"]:.2f} softmax score</div><div class="muted">Selected category: {esc(chosen)}</div></div>', unsafe_allow_html=True)
    band = safety.score_band(crop_top["confidence"])
    st.info(f"**{band['title']}** — {band['text']}")
    for warning in (result.get("quality") or {}).get("warnings", []): st.warning(warning)
    st.markdown("#### All-class top predictions")
    for item in overall: prediction_bar(item)
    st.markdown("#### Selected-plant class ranking")
    st.caption("Original model softmax scores filtered to classes belonging to the selected plant. They are not renormalized and are not calibrated probabilities of correctness.")
    for item in restricted: prediction_bar(item)
    st.markdown('<div class="notice"><b>Model limitation</b> · Softmax scores are model outputs, not calibrated probabilities of correctness. The research evaluation found substantially weaker performance on PlantDoc field-style images than on PlantVillage images. Verify results independently.</div>', unsafe_allow_html=True)
    if "healthy" in crop_top["class_name"].lower(): st.info("A ‘healthy’ label does not guarantee that the plant is disease-free.")
    st.caption(f"Analysed: {result['time']} · File: {result['filename']}")
    return not mismatch

# Sidebar — native Streamlit drawer adapts to mobile.
with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-icon">🌿</div><div class="brand-name">PlantCare AI</div><div class="brand-sub">Leaf intelligence · Research prototype</div></div>', unsafe_allow_html=True)
    current_label = PAGE_LABELS[st.session_state.page]
    st.radio("Workspace", PAGES, index=PAGES.index(current_label), key="nav_choice", label_visibility="collapsed")
    new_page = PAGE_NAMES[st.session_state.nav_choice]
    if new_page != st.session_state.page:
        st.session_state.page = new_page
        st.rerun()
    st.divider()
    st.markdown("#### 🌍 Region")
    st.selectbox("Country / region", ["India","Not selected"], key="region")
    st.divider()
    st.caption("MODEL · DeiT-Small")
    st.caption("DATASET · PlantVillage")
    st.caption("History is temporary and session-based.")
    st.markdown("[View project on GitHub](https://github.com/HSRIPADARAO1108/PlantCare-AI)")

page = st.session_state.page
st.markdown('<div class="topline"><div class="topline-brand">🌱 PLANTCARE AI</div><div class="topline-meta">Evidence-aware leaf analysis &nbsp; <span class="pill">Research prototype</span></div></div>', unsafe_allow_html=True)

# 1. HOME
if page == "Home":
    st.markdown('<section class="hero"><div class="hero-eyebrow">✦ Intelligent plant health research</div><h1>Grow healthier.<br>Understand every leaf.</h1><p>Explore leaf disease classification with a Vision Transformer. Analyse an image, compare model outputs, and review agricultural information with transparent evidence and uncertainty.</p></section>', unsafe_allow_html=True)
    cta, explainer = st.columns([1.1,2.2], gap="large")
    with cta:
        st.button("🔬  Start leaf analysis", type="primary", use_container_width=True, on_click=navigate_to, args=("Check a Leaf",))
    with explainer: st.markdown('<div class="muted" style="padding:.55rem 0">A research assistant for image-based exploration — not an automated agricultural diagnosis.</div>', unsafe_allow_html=True)
    try: classes = load_classes(); crops = get_crops(classes)
    except Exception as exc: st.error(f"Could not load model classes: {exc}"); classes, crops = [], []
    st.markdown("## Your research workspace")
    c1,c2,c3 = st.columns(3)
    with c1: metric_card("Plant categories", str(len(crops)), "Represented in the class mapping")
    with c2: metric_card("Model classes", str(len(classes)), "PlantVillage-trained output labels")
    with c3: metric_card("Recent analyses", str(len(st.session_state.history)), "Stored temporarily in this session")
    st.markdown("## Explore PlantCare AI")
    a,b,c,d = st.columns(4)
    with a: panel("AI image analysis", "Upload a leaf photo and inspect DeiT-Small outputs.", "📷")
    with b: panel("Disease library", "Browse model classes and sourced disease information.", "📚")
    with c: panel("Treatment guidance", "Review record status, references and safety fields.", "🧴")
    with d: panel("Research context", "Understand model evaluation and limitations.", "🧪")
    st.markdown("## A simple three-step workflow")
    a,b,c = st.columns(3)
    with a: panel("01 · Select", "Choose the plant shown in your photograph.", "🌱")
    with b: panel("02 · Upload", "Use a clear, well-lit JPG or PNG image.", "📸")
    with c: panel("03 · Review", "Inspect scores, warnings, references and limitations.", "🔎")
    if crops: st.markdown("## Supported plant categories"); st.write(" · ".join(crops)); st.caption(f"{len(crops)} plant categories · {len(classes)} model classes")
    st.markdown('<div class="notice"><b>Important</b> · PlantVillage images differ from real-world field photos. Never use an AI prediction alone to decide on pesticide or other crop treatment.</div>', unsafe_allow_html=True)

# 2. CHECK A LEAF
elif page == "Check a Leaf":
    page_header("IMAGE ANALYSIS", "Check a leaf", "Upload a clear photograph and review the model output, image checks and supporting information.")
    try: classes = load_classes(); crops = get_crops(classes)
    except Exception as exc: st.error(f"Unable to load model classes: {exc}"); st.stop()
    left,right = st.columns([.95,1.05], gap="large")
    with left:
        st.markdown("### 1. Choose the plant")
        selected_crop = st.selectbox("Plant category", crops, index=None, placeholder="Select the plant in the photo")
        st.caption("This selection filters the displayed class ranking. It does not independently verify plant identity.")
        st.markdown("### 2. Add a leaf photograph")
        upload = st.file_uploader("Drop an image here or browse files", type=["jpg","jpeg","png"], key=f"upload_{st.session_state.upload_key}", help="JPG or PNG · maximum 10 MB")
        image = quality = None
        if upload is not None:
            try:
                image = safety.prepare_image(upload.getvalue())
                quality = safety.assess_image(image)
                st.image(image, caption="Image ready for analysis", use_container_width=True)
                q1,q2,q3 = st.columns(3)
                with q1: metric_card("Width", f"{quality['width']} px", "Image dimensions")
                with q2: metric_card("Height", f"{quality['height']} px", "Image dimensions")
                with q3: metric_card("Brightness", f"{quality['brightness']:.0f}/255", "Mean intensity")
                for warning in quality.get("warnings", []): st.warning(warning)
                with st.expander("View image quality measurements"):
                    st.write(f"Sharpness estimate: {quality['sharpness']:.2f}")
                    st.write(f"Plant-coloured pixel share: {quality['plant_share']:.3f}")
                    st.caption("These simple measurements are not a validated leaf detector.")
            except Exception as exc: st.error(f"Image processing failed: {exc}"); image = None
        st.markdown("### 3. Run the analysis")
        if st.button("✦  Analyse leaf image", type="primary", use_container_width=True, disabled=(image is None or selected_crop is None)): run_analysis(image, upload.name, selected_crop, quality)
        if st.button("↻  Reset analysis", use_container_width=True):
            st.session_state.latest = None; st.session_state.show_details = False; st.session_state.upload_key += 1; st.rerun()
    with right:
        st.markdown("### Prediction results")
        result = st.session_state.latest
        if result is None:
            st.markdown('<div class="result-card"><div style="font-size:2rem">🌿</div><div class="result-name">Your results will appear here</div><p class="muted">Select a plant, upload a leaf image and start the analysis.</p></div>', unsafe_allow_html=True)
            st.markdown('<div class="panel"><h3>What you will see</h3><p>Top model classes, softmax scores, category checks, image-quality warnings and evidence status for supporting content.</p></div>', unsafe_allow_html=True)
        else:
            details_allowed = result_summary(result)
            if details_allowed:
                if st.button("📖  View disease and management information", use_container_width=True): st.session_state.show_details = not st.session_state.show_details
                if st.session_state.show_details:
                    st.markdown("### Disease information"); disease_info(result["predictions"][0]["class_name"])
                    st.markdown("### Treatment and management records"); treatment_info(result["predictions"][0]["class_name"])
            else: st.button("Disease and treatment details blocked by category mismatch", disabled=True, use_container_width=True)

# 3. DISEASE LIBRARY
elif page == "Disease Library":
    page_header("KNOWLEDGE LIBRARY", "Disease library", "Search the classes supported by the current model and inspect source-backed information records.")
    try:
        classes = load_classes(); crops = get_crops(classes)
        f1,f2 = st.columns(2)
        with f1: crop_filter = st.selectbox("Filter by plant", ["All plants"] + crops)
        with f2: query = st.text_input("Search diseases", placeholder="Try: rust, blight, healthy…")
        filtered = [name for name in classes if (crop_filter == "All plants" or crop_of(name) == crop_filter) and query.casefold() in pretty(name).casefold()]
        st.markdown(f"**{len(filtered)} matching classes** · {len(classes)} classes in total")
        if not filtered: st.info("No matching class found. Try another search term or plant filter.")
        else:
            rows = load_disease_rows()
            for start in range(0,len(filtered),2):
                cols = st.columns(2)
                for col,name in zip(cols,filtered[start:start+2]):
                    with col:
                        record = safety.get_info_record(rows,name)
                        verified = bool(record and safety.is_verified(record))
                        status = "Reviewed record" if verified else "Unverified / no reviewed record"
                        st.markdown(f'<div class="info-card"><div class="result-label">{esc(crop_of(name))}</div><h3 style="margin:.4rem 0">{esc(pretty(name).split(" · ",1)[-1])}</h3><span class="pill {"" if verified else "pill-warn"}">{esc(status)}</span></div>',unsafe_allow_html=True)
                        with st.expander("Open disease information"): disease_info(name)
    except Exception as exc: st.error(f"Could not load the disease library: {exc}")

# 4. TREATMENT INFORMATION
elif page == "Treatment Information":
    page_header("AGRICULTURAL REFERENCE", "Treatment information", "Review cultural, biological and chemical records with their evidence and verification status.")
    st.markdown('<div class="danger-note"><b>Safety first</b><br>Do not apply a pesticide based only on an AI prediction. Chemical use must match current local registration and the official product label, crop, target, location and safety instructions.</div>', unsafe_allow_html=True)
    try:
        classes = load_classes(); crops = get_crops(classes)
        f1,f2 = st.columns([1.1,1])
        with f1: selected_crop = st.selectbox("Plant category",crops,key="treatment_crop")
        selected_classes = [name for name in classes if crop_of(name).casefold() == selected_crop.casefold()]
        with f2: selected_class = st.selectbox("Disease class",selected_classes,format_func=pretty)
        approved = safety.usable_treatments(load_treatment_rows(),selected_class,st.session_state.region)
        a,b,c = st.columns(3)
        with a: metric_card("Verified cultural",str(len(approved["cultural"])),"Reviewed records only")
        with b: metric_card("Verified biological",str(len(approved["biological"])),"Reviewed records only")
        with c: metric_card("Verified chemical",str(len(approved["chemical"])),"Region and label fields gated")
        treatment_info(selected_class)
    except Exception as exc: st.error(f"Treatment information error: {exc}")

# 5. HISTORY
elif page == "History":
    page_header("YOUR SESSION", "Prediction history", "Review analyses stored temporarily in the current Streamlit session.", show_notice=False)
    count = len(st.session_state.history)
    st.markdown(f"**{count} of {MAX_HISTORY} recent analyses**")
    if st.button("🗑️  Clear session history",disabled=(count==0)):
        st.session_state.history=[]; st.session_state.latest=None; st.session_state.show_details=False; st.rerun()
    if not count: st.markdown('<div class="result-card"><div style="font-size:2rem">🕘</div><div class="result-name">No analyses yet</div><p class="muted">Your recent analyses appear here while this session remains active.</p></div>',unsafe_allow_html=True)
    for index,entry in enumerate(reversed(st.session_state.history),1):
        with st.container(border=True):
            thumb,details = st.columns([.8,2.2],gap="large")
            with thumb: st.image(entry["thumb"],use_container_width=True)
            with details:
                st.markdown(f"**{index:02d} · {esc(entry['filename'])}**")
                st.caption(f"{entry['time']} · Selected plant: {entry['crop']}")
                st.write(f"All-class top result: **{pretty(entry['overall'][0]['class_name'])}** — {entry['overall'][0]['confidence']:.2f} softmax score")
                st.write(f"Selected-plant top result: **{pretty(entry['predictions'][0]['class_name'])}** — {entry['predictions'][0]['confidence']:.2f} softmax score")
    st.caption("History is session-based, not permanent. It may disappear when the session or runtime ends.")

# 6. ABOUT & RESEARCH
elif page == "About & Research":
    page_header("PROJECT NOTES", "About PlantCare AI", "Model configuration, dataset context and known limitations of this research prototype.")
    st.markdown('<section class="hero"><div class="hero-eyebrow">MODEL OVERVIEW</div><h1 style="font-size:2.1rem">DeiT-Small Vision Transformer</h1><p>The application loads the existing trained checkpoint through the original prediction module. It does not retrain the model.</p></section>',unsafe_allow_html=True)
    a,b,c = st.columns(3)
    with a: panel("Architecture","DeiT-Small · patch-based Vision Transformer.","🧠")
    with b: panel("Training dataset","PlantVillage class mapping and trained checkpoint.","🌿")
    with c: panel("External evaluation","PlantDoc used to examine field-style domain shift.","🌾")
    st.markdown("## Dataset and evaluation context")
    st.markdown("- PlantVillage was used for model training and in-domain evaluation.\n- PlantDoc was used for external field-style evaluation.\n- Strong PlantVillage performance did not transfer to PlantDoc in the reported experiments.\n- Predictions shown here are demonstrations, not new validation results.")
    st.markdown("## Important limitations")
    limitations = ["The model predicts only the 38 classes in its class mapping.","The app does not independently identify plant species.","The selected-plant ranking filters original model scores; it does not verify plant identity.","Softmax scores are not calibrated probabilities of correctness.","Field-style generalization is poor in the current external evaluation.","The model cannot guarantee early disease detection or rule out disease.","Disease and treatment records may be unverified drafts.","A source link does not prove a recommendation is appropriate for the user's region.","This prototype is not a replacement for an agricultural expert."]
    for item in limitations: st.markdown(f"- {item}")
    st.markdown("## Privacy and session data")
    st.write("The app does not intentionally save original uploaded images to a permanent database. Thumbnails, predictions and history remain in Streamlit session memory while the session is active.")
    st.info("Report numerical performance only from saved evaluation outputs and the exact experimental configuration. Do not infer research metrics from an individual app prediction.")

st.markdown('<div class="footer"><b>🌿 PlantCare AI</b><br>M.Tech Computer Science and Engineering · Research Prototype<br>Plant leaf disease classification and model reliability study<br><br>Predictions are not confirmed agricultural diagnoses.</div>',unsafe_allow_html=True)
