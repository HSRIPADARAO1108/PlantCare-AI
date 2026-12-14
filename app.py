"""
PlantCare AI research prototype.

Run from the project directory:
    streamlit run app.py

Requires:
    modules/prediction.py
    modules/safety.py
    data/disease_information.csv
    data/treatment_database.csv
"""
import html
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

# Resolve project root.
if "__file__" in globals():
    APP_DIR = Path(__file__).resolve().parent
else:
    APP_DIR = Path("/content/drive/MyDrive/leafproject/plantcare_ai")

if not APP_DIR.exists():
    raise FileNotFoundError(f"PlantCare AI project folder was not found: {APP_DIR}")

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

st.set_page_config(
    page_title="PlantCare AI",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="auto",
)

required_files = [
    APP_DIR / "modules" / "prediction.py",
    APP_DIR / "modules" / "safety.py",
]
missing_files = [str(path) for path in required_files if not path.is_file()]
if missing_files:
    st.error("Required project files are missing:")
    for path in missing_files:
        st.code(path)
    st.stop()

try:
    from modules import prediction, safety
except Exception as exc:
    st.error("Could not import PlantCare AI modules.")
    st.exception(exc)
    st.stop()

DATA_DIR = APP_DIR / "data"
DISEASE_CSV = DATA_DIR / "disease_information.csv"
TREATMENT_CSV = DATA_DIR / "treatment_database.csv"
MAX_HISTORY = 25

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

    :root {
      --forest: #103D2B;
      --forest-2: #18583C;
      --green: #21834A;
      --leaf: #78B879;
      --sage: #E8F1E6;
      --canvas: #F6F8F3;
      --ink: #172B22;
      --muted: #718078;
      --line: #E1E9DF;
      --white: #FFFFFF;
      --shadow: 0 12px 34px rgba(16,61,43,.075);
    }

    html, body, [class*="css"] {
      font-family: 'DM Sans', sans-serif;
      color: var(--ink);
    }
    .stApp {
      background:
        radial-gradient(circle at 92% 2%, rgba(120,184,121,.15), transparent 25rem),
        linear-gradient(180deg, #F8FAF6 0%, var(--canvas) 100%);
    }
    .block-container {
      max-width: 1500px;
      padding: 1.5rem 2.1rem 3rem;
    }
    h1, h2, h3, h4 {
      font-family: 'Manrope', sans-serif;
      color: var(--forest);
      letter-spacing: -.035em;
    }
    h1 { font-weight: 800; }
    h2 { font-weight: 800; margin-top: 1.35rem; }
    h3 { font-weight: 750; }
    p { line-height: 1.65; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
      background: linear-gradient(160deg, #0B3022 0%, #103D2B 55%, #1B6241 100%);
      border-right: 1px solid rgba(255,255,255,.08);
      min-width: 275px;
    }
    section[data-testid="stSidebar"] > div {
      padding: 1.25rem 1rem 1.5rem;
    }
    section[data-testid="stSidebar"] * { color: #F4FAF4; }
    section[data-testid="stSidebar"] hr {
      border-color: rgba(235,248,237,.18);
      margin: 1.1rem 0;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap: .38rem; }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
      padding: .68rem .8rem;
      border-radius: 13px;
      transition: background .18s ease, transform .18s ease;
      font-weight: 650;
      min-height: 2.65rem;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
      background: rgba(255,255,255,.12);
      transform: translateX(2px);
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
      font-size: .95rem !important;
      margin: 0;
    }
    section[data-testid="stSidebar"] [data-testid="stSelectbox"] label {
      font-weight: 700;
      color: #E8F1E6;
    }

    /* Hero and page headings */
    .hero {
      position: relative;
      isolation: isolate;
      overflow: hidden;
      background:
        radial-gradient(ellipse at 90% 5%, rgba(150,205,133,.38), transparent 34%),
        linear-gradient(112deg, #0D3325 0%, #145239 55%, #287B4C 100%);
      border: 1px solid rgba(255,255,255,.15);
      border-radius: 27px;
      padding: 2.8rem 3rem;
      color: white;
      margin: .15rem 0 1.6rem;
      box-shadow: 0 20px 48px rgba(16,61,43,.17);
    }
    .hero:before {
      content: "";
      position: absolute;
      z-index: -1;
      width: 330px;
      height: 330px;
      right: -95px;
      top: -175px;
      border: 1px solid rgba(255,255,255,.18);
      border-radius: 50%;
      box-shadow: 0 0 0 34px rgba(255,255,255,.035),
                  0 0 0 72px rgba(255,255,255,.025);
    }
    .hero:after {
      content: "✦";
      position: absolute;
      right: 9%;
      bottom: 8%;
      color: rgba(225,248,220,.26);
      font-size: 5.5rem;
      transform: rotate(-14deg);
    }
    .hero h1 {
      color: #FFFFFF;
      font-size: clamp(2.25rem, 4.3vw, 3.65rem);
      font-weight: 800;
      line-height: 1.08;
      margin: .55rem 0 .8rem;
      max-width: 780px;
    }
    .hero p {
      color: #E4F1E5;
      max-width: 760px;
      font-size: 1.04rem;
      margin: 0;
    }
    .eyebrow {
      color: #BDE2C1;
      text-transform: uppercase;
      letter-spacing: .15em;
      font-size: .72rem;
      font-weight: 800;
    }
    .heading {
      color: var(--forest);
      font: 800 2rem/1.2 'Manrope', sans-serif;
      margin: .45rem 0 .35rem;
    }
    .muted { color: var(--muted); }

    /* Cards and status surfaces */
    .panel, .result {
      background: rgba(255,255,255,.94);
      border: 1px solid var(--line);
      border-radius: 20px;
      padding: 1.35rem 1.45rem;
      margin-bottom: 1rem;
      min-height: 100%;
      box-shadow: var(--shadow);
      transition: transform .18s ease, box-shadow .18s ease;
    }
    .panel:hover {
      transform: translateY(-2px);
      box-shadow: 0 16px 36px rgba(16,61,43,.11);
    }
    .panel h3 {
      color: var(--forest);
      font-size: 1.06rem;
      margin: 0 0 .5rem;
    }
    .panel p { color: var(--muted); margin: 0; }
    .result {
      border-color: #C8DEC9;
      background: linear-gradient(145deg, #FFFFFF 0%, #F0F7EF 100%);
    }
    .result-name {
      color: var(--forest);
      font: 800 1.55rem/1.25 'Manrope', sans-serif;
      margin: .6rem 0;
      overflow-wrap: anywhere;
    }
    .score {
      color: #207444;
      font-size: 1.22rem;
      font-weight: 800;
    }
    .notice {
      background: #FFF7E5;
      border: 1px solid #F0DDAA;
      border-radius: 15px;
      padding: 1rem 1.1rem;
      color: #705512;
      margin: 1rem 0;
      line-height: 1.6;
    }
    .draft {
      background: #FFF8E8;
      border: 1px solid #EED7A4;
      border-radius: 14px;
      padding: 1rem;
      margin: .6rem 0;
      color: #654C12;
    }
    .verified {
      background: #EDF8F0;
      border: 1px solid #B9DDC4;
      border-radius: 14px;
      padding: 1rem;
      margin: .6rem 0;
      color: #205D39;
    }
    .footer {
      color: #829086;
      text-align: center;
      padding: 2.2rem 0 .8rem;
      font-size: .84rem;
      line-height: 1.8;
    }

    /* Native Streamlit controls */
    div.stButton > button {
      border-radius: 13px;
      font-weight: 750;
      min-height: 2.9rem;
      padding: .62rem 1.1rem;
      border: 1px solid #D4E2D5;
      transition: all .18s ease;
    }
    div.stButton > button[kind="primary"] {
      background: linear-gradient(110deg, #145239, #21834A);
      border: 0;
      color: white;
      box-shadow: 0 7px 18px rgba(23,75,54,.18);
    }
    div.stButton > button:hover {
      transform: translateY(-1px);
      box-shadow: 0 9px 20px rgba(23,75,54,.12);
      border-color: #8FB99A;
    }
    div[data-testid="stFileUploader"] {
      background: rgba(255,255,255,.88);
      border: 1.5px dashed #9FBEA5;
      border-radius: 17px;
      padding: .75rem;
    }
    div[data-testid="stMetric"] {
      background: #FFFFFF;
      border: 1px solid var(--line);
      border-radius: 15px;
      padding: .8rem .95rem;
      box-shadow: 0 4px 14px rgba(16,61,43,.035);
    }
    div[data-testid="stMetricLabel"] { color: var(--muted); }
    div[data-testid="stProgress"] > div { border-radius: 99px; }
    .stExpander {
      border: 1px solid var(--line);
      border-radius: 15px;
      background: rgba(255,255,255,.82);
    }
    div[data-testid="stTabs"] button { font-weight: 700; }
    .stAlert { border-radius: 14px; }

    /* Tablet */
    @media (max-width: 900px) {
      .block-container { max-width: 100%; padding: 1rem 1rem 2rem; }
      .hero { padding: 1.9rem 1.6rem; border-radius: 22px; }
      .hero h1 { font-size: clamp(2rem, 5vw, 2.7rem); }
      section[data-testid="stSidebar"] { min-width: 0; }
    }

    /* Mobile */
    @media (max-width: 640px) {
      .block-container {
        padding: .7rem .72rem 1.4rem !important;
        max-width: 100% !important;
      }
      h1 { font-size: 1.65rem !important; line-height: 1.2 !important; }
      h2 { font-size: 1.32rem !important; margin-top: 1rem !important; }
      h3 { font-size: 1.05rem !important; }
      p { font-size: .93rem; line-height: 1.55; }
      .hero {
        padding: 1.35rem 1.05rem !important;
        margin: 0 0 1rem !important;
        border-radius: 18px !important;
      }
      .hero h1 {
        font-size: clamp(1.8rem, 8vw, 2.3rem) !important;
        line-height: 1.12 !important;
        max-width: 100%;
      }
      .hero p { font-size: .92rem !important; max-width: 100%; }
      .hero:before { width: 180px; height: 180px; right: -90px; top: -95px; }
      .hero:after { font-size: 2.4rem; right: 5%; bottom: 4%; }
      .heading { font-size: 1.5rem !important; line-height: 1.2; }
      .panel, .result {
        padding: .95rem !important;
        border-radius: 16px !important;
        min-height: 0 !important;
        overflow-wrap: anywhere;
      }
      .result-name { font-size: 1.2rem !important; }
      .score { font-size: 1.08rem; }
      .notice, .draft, .verified { padding: .78rem !important; font-size: .88rem; }

      /* Stack all Streamlit columns on narrow phones. */
      div[data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: .6rem !important;
      }
      div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
        flex: 1 1 100% !important;
        width: 100% !important;
        min-width: 100% !important;
      }
      div.stButton > button,
      div[data-testid="stDownloadButton"] button {
        width: 100% !important;
        min-height: 2.85rem;
        white-space: normal !important;
      }
      div[data-testid="stFileUploader"] {
        padding: .5rem !important;
        border-radius: 14px !important;
      }
      div[data-testid="stMetric"] { padding: .62rem .7rem !important; }
      div[data-testid="stMetricValue"] { font-size: 1.2rem !important; }
      div[data-testid="stTabs"] [role="tablist"] {
        gap: .2rem;
        overflow-x: auto;
        flex-wrap: nowrap;
      }
      div[data-testid="stTabs"] button[role="tab"] {
        flex: 0 0 auto;
        white-space: nowrap;
        padding: .42rem .6rem;
        font-size: .8rem;
      }
      section[data-testid="stSidebar"] { min-width: 0 !important; }
      section[data-testid="stSidebar"] > div { padding: .8rem .7rem; }
      section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: .52rem .62rem;
        min-height: 2.45rem;
      }
      .footer { padding: 1.4rem .35rem .5rem; font-size: .76rem; }
      [data-testid="stMarkdownContainer"],
      [data-testid="stCaptionContainer"] {
        overflow-wrap: anywhere;
        word-break: normal;
      }
      img { max-width: 100%; height: auto; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: .01ms !important;
        transition-duration: .01ms !important;
        scroll-behavior: auto !important;
      }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DEFAULTS = {
    "page": "Home",
    "history": [],
    "latest": None,
    "region": "India",
    "show_details": False,
    "upload_key": 0,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

PAGES = [
    "Home",
    "Check a Leaf",
    "Disease Library",
    "Treatment Information",
    "History",
    "About & Research",
]


@st.cache_resource(show_spinner="Loading trained DeiT-Small model...")
def load_model():
    return prediction.load_prediction_model()


@st.cache_data(show_spinner=False)
def load_classes():
    return list(prediction.load_class_names())


@st.cache_data(show_spinner=False)
def load_disease_rows():
    return safety.load_rows(DISEASE_CSV)


@st.cache_data(show_spinner=False)
def load_treatment_rows():
    return safety.load_rows(TREATMENT_CSV)


def crop_of(class_name):
    return str(class_name).partition("___")[0].replace("_", " ").strip()


def pretty(class_name):
    crop, separator, disease = str(class_name).partition("___")
    crop = crop.replace("_", " ").strip()
    disease = disease.replace("_", " ").strip()
    return f"{crop} — {disease}" if separator else crop


def get_crops(classes):
    return sorted({crop_of(name) for name in classes})


def page_header(title, description):
    st.markdown(
        f'<div class="heading">{html.escape(title)}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<p class="muted">{html.escape(description)}</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="notice"><b>Research prototype:</b> '
        'Predictions are not confirmed agricultural diagnoses. '
        'Verify results with a qualified agricultural expert before taking action.</div>',
        unsafe_allow_html=True,
    )


def top_predictions(probabilities, class_names, indices=None, limit=3):
    import numpy as np

    values = np.asarray(probabilities, dtype=float).reshape(-1)
    if len(values) != len(class_names):
        raise ValueError(
            f"Model returned {len(values)} scores for {len(class_names)} classes."
        )
    candidates = list(range(len(class_names))) if indices is None else list(indices)
    if not candidates:
        raise ValueError("No classes found for the selected plant.")

    ranked = sorted(candidates, key=lambda index: values[index], reverse=True)[:limit]
    return [
        {
            "rank": rank,
            "class_name": class_names[index],
            "confidence": float(values[index] * 100),
        }
        for rank, index in enumerate(ranked, 1)
    ]


def predict(image, selected_crop):
    model, class_names = load_model()
    output = prediction.predict_image(image, model, class_names)

    if not isinstance(output, dict) or "probabilities" not in output:
        raise ValueError("prediction.py must return a dict containing 'probabilities'.")

    probabilities = output["probabilities"]
    overall = top_predictions(probabilities, class_names)

    crop_indices = [
        index for index, name in enumerate(class_names)
        if crop_of(name).casefold() == selected_crop.casefold()
    ]
    restricted = top_predictions(probabilities, class_names, crop_indices)
    return restricted, overall


def run_analysis(image, filename, crop, quality):
    try:
        with st.spinner("Analysing image with the trained Vision Transformer..."):
            restricted, overall = predict(image, crop)

        result = {
            "filename": filename,
            "crop": crop,
            "predictions": restricted,
            "overall": overall,
            "quality": quality,
            "time": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        }
        st.session_state.latest = result
        st.session_state.show_details = False

        thumbnail = image.copy()
        thumbnail.thumbnail((220, 220))
        st.session_state.history.append(
            {
                "filename": filename,
                "crop": crop,
                "predictions": restricted,
                "overall": overall,
                "time": result["time"],
                "thumb": thumbnail,
            }
        )
        st.session_state.history = st.session_state.history[-MAX_HISTORY:]
        st.success("Analysis completed.")
    except Exception as exc:
        st.error(f"Prediction failed: {exc}")
        st.exception(exc)


def disease_info(class_name):
    """Display sourced disease information with a clear verification status."""
    try:
        row = safety.get_info_record(load_disease_rows(), class_name)
    except Exception as exc:
        st.error(f"Disease database error: {exc}")
        return

    if row is None:
        st.info("No sourced information record is available for this class.")
        return

    verified = safety.is_verified(row)
    if verified:
        st.markdown(
            '<div class="verified"><b>Reviewed record</b><br>'
            'This record is marked verified in the project CSV. '
            'This is not a guarantee of diagnosis.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="draft"><b>Unverified information draft</b><br>'
            'This text has not been marked as reviewed. Treat it as background '
            'information only; confirm it with the cited source and a local expert.</div>',
            unsafe_allow_html=True,
        )

    for label, key in [
        ("Description", "description"),
        ("Symptoms", "symptoms"),
        ("Possible causes", "causes"),
        ("Prevention / general management", "prevention"),
    ]:
        value = row.get(key, "").strip()
        if value:
            st.markdown(f"**{label}**")
            st.write(value)

    if row.get("source_name"):
        st.caption(f"Reference: {row['source_name']}")
    if row.get("source_url"):
        st.markdown(f"[Open source reference]({row['source_url']})")
    if row.get("retrieved_date"):
        st.caption(f"Source recorded in database: {row['retrieved_date']}")


def _render_treatment_row(row, draft=False):
    st.markdown(f"#### {html.escape(row.get('name', 'Management information'))}")

    fields = [
        ("Active ingredient", "active_ingredient"),
        ("How it works", "how_it_works"),
        ("Application / management method", "application_method"),
        ("Label dosage", "label_dosage"),
        ("Pre-harvest interval", "pre_harvest_interval"),
        ("Safety precautions", "safety_precautions"),
        ("Crop", "approved_crop"),
        ("Target", "approved_disease"),
        ("Region", "region_country"),
    ]
    for label, field in fields:
        value = row.get(field, "").strip()
        if value:
            st.write(f"**{label}:** {value}")

    if row.get("source_name"):
        st.caption(f"Source: {row['source_name']}")
    if row.get("source_url"):
        st.markdown(f"[Open source reference]({row['source_url']})")
    if row.get("retrieved_date"):
        st.caption(f"Recorded: {row['retrieved_date']}")
    st.divider()


def treatment_info(class_name):
    """Show verified records separately from unverified draft records."""
    try:
        all_rows = safety.get_treatment_records(load_treatment_rows(), class_name)
        verified = safety.usable_treatments(
            load_treatment_rows(), class_name, st.session_state.region
        )
    except Exception as exc:
        st.error(f"Treatment database error: {exc}")
        return

    draft_rows = [row for row in all_rows if not safety.is_verified(row)]
    verified_total = sum(len(items) for items in verified.values())

    st.markdown(
        '<div class="notice"><b>Safety:</b> Do not apply a pesticide based only '
        'on an AI prediction. Chemical use must be checked against current Indian '
        'registration and the official product label for the crop and target.</div>',
        unsafe_allow_html=True,
    )

    if verified_total:
        st.markdown("#### Reviewed treatment records")
        tabs = st.tabs(["Cultural practices", "Biological options", "Chemical information"])
        sections = [
            ("cultural", "No reviewed cultural practices are available."),
            ("biological", "No reviewed biological options are available."),
            ("chemical", "No reviewed chemical information is available for this crop and region."),
        ]
        for tab, (key, empty_message) in zip(tabs, sections):
            with tab:
                rows = verified.get(key, [])
                if not rows:
                    st.info(empty_message)
                else:
                    for row in rows:
                        _render_treatment_row(row)
    else:
        st.info(
            "There are currently no treatment records marked verified for this class. "
            "The draft notes below are not confirmed treatment recommendations."
        )

    if draft_rows:
        st.markdown("#### Unverified draft management notes")
        st.warning(
            "These records are drafts generated from the disease-information "
            "prevention field. They have not been independently validated as "
            "treatment protocols. Do not interpret them as product or dosage advice."
        )
        for row in draft_rows:
            _render_treatment_row(row, draft=True)
    elif not verified_total:
        st.info("No sourced treatment records are currently available for this class.")

    if st.session_state.region == "India":
        st.caption(
            "India selected. No claim of Indian pesticide registration is made "
            "unless the specific product registration and label have been checked."
        )


# Sidebar
with st.sidebar:
    st.markdown(
        "<div style='padding:12px 0 20px'>"
        "<div style='font-size:2rem'>🌿</div>"
        "<div style='font-size:1.55rem;font-weight:800'>PlantCare AI</div>"
        "<div style='color:#c5dfcf'>Plant disease research prototype</div></div>",
        unsafe_allow_html=True,
    )
    st.radio("Navigation", PAGES, key="page", label_visibility="collapsed")
    st.divider()
    st.markdown("### 🌍 Region")
    st.selectbox("Country", ["India", "Not selected"], key="region")
    st.divider()
    st.caption("DeiT-Small · PlantVillage-trained model")
    st.caption("History is temporary and held in session memory.")

page = st.session_state.page

if page == "Home":
    st.markdown(
        """
        <div class="hero">
          <div class="eyebrow">✦ Intelligent plant health research</div>
          <h1>Grow healthier.<br>Understand every leaf.</h1>
          <p>PlantCare AI explores leaf disease classification with a Vision Transformer.
          Analyse an image, compare model predictions, and review agricultural information
          with transparent evidence and uncertainty.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("## Research dashboard")
    st.write(
        "Analyse a leaf image, inspect the model's predictions, and review the "
        "limitations and source status of the accompanying agricultural information."
    )

    c1, c2, c3 = st.columns(3)
    for column, title, description in [
        (c1, "📷 Image analysis", "Upload a JPG or PNG leaf image."),
        (c2, "🧠 Model predictions", "Compare unrestricted and plant-restricted scores."),
        (c3, "📚 Agricultural information", "Review sourced information and its verification status."),
    ]:
        with column:
            st.markdown(
                f'<div class="panel"><h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown("## How it works")
    a, b, c = st.columns(3)
    for column, number, title, description in [
        (a, "01", "Select a plant", "Choose the plant category shown in the image."),
        (b, "02", "Upload an image", "Use a clear photograph with the leaf in focus."),
        (c, "03", "Review output", "Check predictions, warnings and limitations."),
    ]:
        with column:
            st.markdown(
                f'<div class="panel"><h3 style="font-size:1.7rem;color:#23845a">{number}</h3>'
                f'<h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    def go_to_leaf_analysis():
        st.session_state.page = "Check a Leaf"

    st.button(
        "📷 Start leaf analysis",
        type="primary",
        use_container_width=True,
        on_click=go_to_leaf_analysis,
    )

    try:
        classes = load_classes()
        crops = get_crops(classes)
        st.markdown("## Supported plants")
        st.write(", ".join(crops))
        st.caption(f"{len(crops)} plant categories · {len(classes)} trained classes")
    except Exception as exc:
        st.warning(f"Could not load model classes: {exc}")


elif page == "Check a Leaf":
    page_header(
        "Leaf disease analysis",
        "Select a plant category, upload a photograph, and examine the model output.",
    )

    try:
        classes = load_classes()
        crops = get_crops(classes)
    except Exception as exc:
        st.error(f"Unable to load model classes: {exc}")
        st.stop()

    left, right = st.columns([0.95, 1.05], gap="large")

    with left:
        st.markdown("### 1. Select plant")
        selected_crop = st.selectbox(
            "Plant category",
            crops,
            index=None,
            placeholder="Choose the plant shown",
        )
        st.caption(
            "This selection filters a second set of scores. It does not verify plant identity."
        )

        st.markdown("### 2. Upload leaf photograph")
        upload = st.file_uploader(
            "JPG, JPEG or PNG · maximum 10 MB",
            type=["jpg", "jpeg", "png"],
            key=f"upload_{st.session_state.upload_key}",
        )

        image = None
        quality = None
        if upload is not None:
            try:
                image = safety.prepare_image(upload.getvalue())
                quality = safety.assess_image(image)
                st.image(image, caption="Uploaded image", use_container_width=True)

                q1, q2, q3 = st.columns(3)
                q1.metric("Width", f"{quality['width']} px")
                q2.metric("Height", f"{quality['height']} px")
                q3.metric("Brightness", f"{quality['brightness']:.0f}/255")

                for warning in quality.get("warnings", []):
                    st.warning(warning)

                with st.expander("Image quality measurements"):
                    st.write(f"Sharpness: {quality['sharpness']:.2f}")
                    st.write(f"Plant-coloured pixel share: {quality['plant_share']:.3f}")
                    st.caption(
                        "These simple measurements are not a validated leaf detector."
                    )
            except Exception as exc:
                st.error(f"Image processing failed: {exc}")
                image = None

        st.markdown("### 3. Analyse")
        button1, button2 = st.columns(2)
        with button1:
            analyse = st.button(
                "⚡ Analyse leaf",
                type="primary",
                disabled=(image is None or selected_crop is None),
                use_container_width=True,
            )
        with button2:
            if st.button("↻ Start over", use_container_width=True):
                st.session_state.latest = None
                st.session_state.show_details = False
                st.session_state.upload_key += 1
                st.rerun()

        if analyse:
            run_analysis(image, upload.name, selected_crop, quality)

    with right:
        st.markdown("### 4. Prediction results")
        result = st.session_state.latest

        if result is None:
            st.markdown(
                '<div class="panel"><h3>🌱 Waiting for analysis</h3>'
                '<p>Select a plant, upload an image and press Analyse leaf.</p></div>',
                unsafe_allow_html=True,
            )
        else:
            overall = result["overall"]
            restricted = result["predictions"]
            chosen_crop = result["crop"]
            unrestricted_top = overall[0]
            restricted_top = restricted[0]

            predicted_crop = crop_of(unrestricted_top["class_name"])
            crop_mismatch = predicted_crop.casefold() != chosen_crop.casefold()

            if crop_mismatch:
                st.error(
                    f"Plant-category mismatch: you selected '{chosen_crop}', but "
                    f"the highest unrestricted model class belongs to '{predicted_crop}' "
                    f"({unrestricted_top['confidence']:.2f}% softmax score). "
                    "Check the selected plant and image. Disease-specific treatment "
                    "information is blocked for this result."
                )
            else:
                st.warning(
                    "The highest unrestricted prediction belongs to the selected "
                    "plant. This agreement does not prove that the plant or disease "
                    "has been correctly identified."
                )

            st.markdown(
                f'<div class="result"><div class="muted">TOP PLANT-RESTRICTED CLASS</div>'
                f'<div class="result-name">{html.escape(pretty(restricted_top["class_name"]))}</div>'
                f'<div class="score">{restricted_top["confidence"]:.2f}% softmax score</div>'
                f'<p class="muted">Selected category: {html.escape(chosen_crop)}</p></div>',
                unsafe_allow_html=True,
            )

            band = safety.score_band(restricted_top["confidence"])
            st.info(f"**{band['title']}** — {band['text']}")

            st.markdown("#### Unrestricted top 3 — all model classes")
            for item in overall:
                st.progress(
                    min(max(item["confidence"] / 100, 0), 1),
                    text=f"{pretty(item['class_name'])} · {item['confidence']:.2f}%",
                )

            st.divider()
            st.markdown("#### Plant-restricted top 3")
            st.caption(
                "Scores are renormalized among classes for the selected plant. "
                "They are not calibrated probabilities of correctness."
            )
            for item in restricted:
                st.progress(
                    min(max(item["confidence"] / 100, 0), 1),
                    text=f"{pretty(item['class_name'])} · {item['confidence']:.2f}%",
                )

            st.markdown(
                '<div class="notice"><b>Important:</b> Softmax scores are model outputs, '
                'not calibrated probabilities of correctness. The current research model '
                'performed substantially worse on PlantDoc field-style images than on '
                'PlantVillage images. Verify results independently.</div>',
                unsafe_allow_html=True,
            )

            if "healthy" in restricted_top["class_name"].lower():
                st.info(
                    "A 'healthy' model label does not guarantee that the plant is disease-free."
                )

            st.caption(f"Analysed: {result['time']} · File: {result['filename']}")

            if crop_mismatch:
                st.button(
                    "Disease and treatment information unavailable",
                    disabled=True,
                    use_container_width=True,
                    help="Resolve the crop mismatch and run the analysis again.",
                )
            else:
                if st.button(
                    "Show disease and treatment information",
                    use_container_width=True,
                ):
                    st.session_state.show_details = not st.session_state.show_details

                if st.session_state.show_details:
                    st.markdown("### Disease information")
                    disease_info(restricted_top["class_name"])
                    st.markdown("### Treatment / management information")
                    treatment_info(restricted_top["class_name"])


elif page == "Disease Library":
    page_header(
        "Disease library",
        "Browse the 38 classes represented by the current model.",
    )
    try:
        classes = load_classes()
        crops = get_crops(classes)
        col1, col2 = st.columns(2)
        with col1:
            crop_filter = st.selectbox("Plant filter", ["All plants"] + crops)
        with col2:
            query = st.text_input("Search class", placeholder="rust, blight, healthy...")

        filtered = [
            name for name in classes
            if (
                crop_filter == "All plants"
                or crop_of(name) == crop_filter
            )
            and query.casefold() in pretty(name).casefold()
        ]
        st.caption(f"Showing {len(filtered)} of {len(classes)} classes.")

        for name in filtered:
            with st.expander("🌿 " + pretty(name)):
                disease_info(name)

        if not filtered:
            st.info("No matching class found.")
    except Exception as exc:
        st.error(f"Could not load classes: {exc}")


elif page == "Treatment Information":
    page_header(
        "Agricultural treatment information",
        "Review management notes and check whether each record is verified.",
    )
    st.markdown(
        '<div class="panel"><h3>Safety first</h3><p>Do not select or apply a pesticide '
        'based only on an AI prediction. Chemical use must match current Indian '
        'registration and the official product label, crop, target, location and '
        'safety instructions.</p></div>',
        unsafe_allow_html=True,
    )
    try:
        classes = load_classes()
        selected_class = st.selectbox(
            "Select model class",
            classes,
            format_func=pretty,
        )
        treatment_info(selected_class)
    except Exception as exc:
        st.error(f"Treatment information error: {exc}")


elif page == "History":
    page_header(
        "Prediction history",
        "Entries are held in Streamlit session memory, not a permanent record.",
    )
    if st.button("🗑️ Clear history"):
        st.session_state.history = []
        st.session_state.latest = None
        st.session_state.show_details = False
        st.rerun()

    if not st.session_state.history:
        st.info("No analyses recorded in this session.")

    for entry in reversed(st.session_state.history):
        with st.expander(f"{entry['filename']} · {entry['time']}"):
            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(entry["thumb"], use_container_width=True)
            with col2:
                st.write(f"Selected plant: {entry['crop']}")
                st.write(
                    f"Unrestricted: {pretty(entry['overall'][0]['class_name'])} — "
                    f"{entry['overall'][0]['confidence']:.2f}%"
                )
                st.write(
                    f"Plant-restricted: {pretty(entry['predictions'][0]['class_name'])} — "
                    f"{entry['predictions'][0]['confidence']:.2f}%"
                )

    st.caption("History may disappear when the session or Colab runtime ends.")


elif page == "About & Research":
    page_header(
        "About PlantCare AI",
        "Research background, model configuration and limitations.",
    )
    st.markdown(
        '<div class="panel"><h3>Model architecture</h3><p>DeiT-Small Vision '
        'Transformer fine-tuned using PlantVillage images. The application loads '
        'the existing checkpoint through modules/prediction.py; it does not '
        'retrain the model.</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown("### Dataset and evaluation context")
    st.write(
        "- PlantVillage was used for model training and in-domain evaluation.\n"
        "- PlantDoc was used for external field-style evaluation.\n"
        "- Strong PlantVillage performance did not transfer to PlantDoc.\n"
        "- Application predictions are demonstrations, not new validation results."
    )
    st.markdown("### Important limitations")
    limitations = [
        "The model predicts only the 38 classes in its class mapping.",
        "The app does not independently identify the plant species.",
        "Plant-restricted scores are conditional scores, not independent confirmation.",
        "Softmax scores are not calibrated probabilities of correctness.",
        "Field-style generalization is poor in the current evaluation.",
        "The model cannot guarantee early disease detection.",
        "Disease and treatment records may be unverified drafts.",
        "A visible source link does not itself prove that a recommendation is appropriate for India.",
        "This prototype is not a replacement for an agricultural expert.",
    ]
    for item in limitations:
        st.markdown("- " + item)

    st.info(
        "Report numerical performance only from saved evaluation outputs and the exact experimental configuration."
    )
    st.markdown("### Privacy")
    st.write(
        "The app does not intentionally save original uploaded images to a permanent "
        "application database. Thumbnails and results remain in session memory while "
        "the session is active."
    )


st.markdown(
    """
    <div class="footer">
    <strong>🌿 PlantCare AI</strong><br>
    M.Tech Computer Science and Engineering · Research Prototype<br>
    Plant disease image classification and model reliability study<br><br>
    Predictions are not confirmed agricultural diagnoses.
    </div>
    """,
    unsafe_allow_html=True,
)
