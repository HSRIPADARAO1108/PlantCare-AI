        word-break: normal;
      }
      img { max-width: 100%; height: auto; }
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


def disease_info(class_name):        word-break: normal;
      }
      img { max-width: 100%; height: auto; }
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
