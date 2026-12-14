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
      --forest: #123d2d;
      --forest-2: #1c6245;
      --leaf: #6fa77b;
      --sage: #e5eee3;
      --cream: #f7f7f0;
      --ink: #1b3025;
      --muted: #6b7c70;
      --line: #dfe8dc;
    }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: radial-gradient(ellipse at 92% 0%, #e8f1e5 0, transparent 30%), var(--cream); color: var(--ink); }
    .block-container { max-width: 1480px; padding: 1.5rem 2.3rem 3rem; }
    h1,h2,h3 { font-family: 'Manrope', sans-serif; letter-spacing: -.035em; color: var(--forest); }
    h2 { font-weight: 800; margin-top: 1.35rem; }
    h3 { font-weight: 750; }
    p { line-height: 1.7; }

    /* Sidebar: quiet, premium navigation */
    section[data-testid="stSidebar"] { background: linear-gradient(165deg, #102f25 0%, #174b36 58%, #1d6546 100%); min-width: 285px; }
    section[data-testid="stSidebar"] > div { padding: 1.25rem 1rem; }
    section[data-testid="stSidebar"] * { color: #f5fbf5; }
    section[data-testid="stSidebar"] hr { border-color: rgba(235,248,237,.2); margin: 1.2rem 0; }
    section[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap: .38rem; }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label { padding: .68rem .8rem; border-radius: 13px; transition: all .18s ease; font-weight: 650; min-height: 2.7rem; }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background: rgba(255,255,255,.12); transform: translateX(2px); }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label p { font-size: .96rem !important; margin: 0; }
    section[data-testid="stSidebar"] [data-testid="stRadio"] input { accent-color: #a9d7a9; }
    section[data-testid="stSidebar"] [data-testid="stSelectbox"] label { font-weight: 700; }
