"""Safety and content-gating helpers for PlantCare AI.

This module deliberately separates:
- source-backed but unverified draft content, which may be displayed with a warning;
- verified content, which may be displayed as reviewed information;
- chemical records, which require complete crop, disease, region and label fields.

Softmax scores are not calibrated probabilities of correctness.
"""
import csv
import io
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
from PIL import Image, ImageOps

MAX_FILE_MB = 10
MAX_PIXELS = 40_000_000
MIN_SIDE_PX = 150
DARK_MEAN = 45
BRIGHT_MEAN = 215
BLUR_MIN = None
GREEN_MIN = None

INFO_COLUMNS = [
    "class_name", "description", "symptoms", "causes", "prevention",
    "source_name", "source_url", "retrieved_date", "verified_by_me"
]
TREATMENT_COLUMNS = [
    "class_name", "treatment_type", "name", "active_ingredient",
    "how_it_works", "application_method", "label_dosage",
    "pre_harvest_interval", "safety_precautions", "approved_crop",
    "approved_disease", "region_country", "source_name", "source_url",
    "retrieved_date", "verified_by_me"
]


def _truthy(value):
    return str(value).strip().lower() in ("true", "yes", "1", "y")


def valid_https_url(value):
    """True only for a syntactically valid HTTPS URL with a host."""
    try:
        parsed = urlparse(str(value).strip())
        return parsed.scheme == "https" and bool(parsed.netloc)
    except Exception:
        return False


def prepare_image(raw_bytes):
    """Convert uploaded JPEG/PNG bytes to an RGB PIL image."""
    if len(raw_bytes) > MAX_FILE_MB * 1024 * 1024:
        raise ValueError(f"The file is larger than {MAX_FILE_MB} MB.")
    try:
        img = Image.open(io.BytesIO(raw_bytes))
    except Exception as exc:
        raise ValueError("The file is not a valid readable image.") from exc

    if img.format not in ("JPEG", "PNG"):
        raise ValueError("Only JPG, JPEG and PNG images are supported.")

    width, height = img.size
    if width * height > MAX_PIXELS:
        raise ValueError(
            f"The image is too large ({width} x {height} pixels). "
            "Please use a smaller photo."
        )

    try:
        img = ImageOps.exif_transpose(img)
    except Exception:
        pass

    if img.mode in ("RGBA", "LA") or (
        img.mode == "P" and "transparency" in img.info
    ):
        rgba = img.convert("RGBA")
        background = Image.new("RGB", rgba.size, (255, 255, 255))
        background.paste(rgba, mask=rgba.split()[-1])
        return background

    return img.convert("RGB")


def assess_image(img):
    """Return simple image measurements and non-diagnostic warnings."""
    width, height = img.size
    small = img.copy()
    small.thumbnail((256, 256))
    grey = np.asarray(small.convert("L"), dtype=np.float32)

    brightness = float(grey.mean())
    laplacian = (
        4 * grey[1:-1, 1:-1]
        - grey[:-2, 1:-1]
        - grey[2:, 1:-1]
        - grey[1:-1, :-2]
        - grey[1:-1, 2:]
    )
    sharpness = float(laplacian.var())

    hsv = np.asarray(small.convert("HSV"), dtype=np.int32)
    hue, saturation, value = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    plant_share = float(
        ((hue >= 25) & (hue <= 120) & (saturation >= 40) & (value >= 40)).mean()
    )

    warnings = []
    if min(width, height) < MIN_SIDE_PX:
        warnings.append(
            f"The image is small ({width} x {height} px). Fine details may be lost."
        )
    if brightness < DARK_MEAN:
        warnings.append("The image is very dark. Try taking the photo in daylight.")
    if brightness > BRIGHT_MEAN:
        warnings.append("The image is very bright or washed out. Avoid direct sun and flash.")
    if BLUR_MIN is not None and sharpness < BLUR_MIN:
        warnings.append("The image may be blurry. Focus on the leaf and hold the camera steady.")
    if GREEN_MIN is not None and plant_share < GREEN_MIN:
        warnings.append("Little plant-coloured area was detected; check that the image shows a leaf.")

    return {
        "width": width,
        "height": height,
        "brightness": brightness,
        "sharpness": sharpness,
        "plant_share": plant_share,
        "warnings": warnings,
    }


def score_band(score):
    """Describe a softmax score without claiming calibrated correctness."""
    score = float(score)
    if score < 40:
        return {
            "level": "low",
            "title": "Lower model score",
            "text": (
                "The model assigns a relatively low softmax score to its top class. "
                "This score is not a calibrated probability of correctness."
            ),
        }
    if score < 80:
        return {
            "level": "medium",
            "title": "Intermediate model score",
            "text": (
                "The model score is intermediate. It does not establish that the "
                "predicted class is correct."
            ),
        }
    return {
        "level": "high",
        "title": "High model score",
        "text": (
            "The model assigns a high softmax score, but this is not a calibrated "
            "probability and does not confirm the diagnosis."
        ),
    }


# Backward-compatible name. It no longer makes unsupported PlantDoc accuracy claims.
def confidence_tier(score):
    return score_band(score)


def load_rows(path):
    """Read a CSV into stripped dictionaries. Missing files return an empty list."""
    path = Path(path)
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        return [
            {(key or "").strip(): (value or "").strip()
             for key, value in row.items()}
            for row in reader
        ]


def is_verified(row):
    return _truthy(row.get("verified_by_me")) and valid_https_url(row.get("source_url"))


def get_info_record(rows, class_name):
    """Return a sourced information row, including its verification status."""
    for row in rows:
        if (
            row.get("class_name") == class_name
            and row.get("description", "").strip()
            and valid_https_url(row.get("source_url"))
        ):
            return row
    return None


def get_verified_info(rows, class_name):
    """Return only a verified disease-information row."""
    for row in rows:
        if row.get("class_name") == class_name and is_verified(row):
            return row
    return None


def get_treatment_records(rows, class_name):
    """Return sourced records for display with their verified/draft status."""
    return [
        row for row in rows
        if (
            row.get("class_name") == class_name
            and row.get("name", "").strip()
            and valid_https_url(row.get("source_url"))
        )
    ]


def usable_treatments(rows, class_name, region):
    """Return verified treatments only.

    Chemical entries require region match, crop/disease identification,
    dosage, pre-harvest interval and safety instructions. This is a data
    completeness gate, not proof of government registration.
    """
    out = {"cultural": [], "biological": [], "chemical": []}

    for row in rows:
        if row.get("class_name") != class_name or not is_verified(row):
            continue

        kind = row.get("treatment_type", "").strip().lower()
        if kind in ("cultural", "biological"):
            out[kind].append(row)
        elif kind == "chemical":
            complete_label_fields = all(
                row.get(field, "").strip()
                for field in (
                    "approved_crop",
                    "approved_disease",
                    "label_dosage",
                    "pre_harvest_interval",
                    "safety_precautions",
                    "region_country",
                )
            )
            region_matches = (
                region
                and region != "Not selected"
                and row.get("region_country", "").strip().casefold()
                == region.strip().casefold()
            )
            if complete_label_fields and region_matches:
                out["chemical"].append(row)

    return out
