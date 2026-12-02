from datetime import date
from functools import lru_cache

import joblib
import pandas as pd

from ml.config import CATEGORY_OPTIONS, CURVE_YEARS, FEATURES, MODEL_PATH, NUMERIC_RANGES


class ModelNotReady(Exception):
    pass


class ValidationError(Exception):
    def __init__(self, errors):
        super().__init__("Invalid input")
        self.errors = errors


@lru_cache(maxsize=1)
def get_bundle():
    if not MODEL_PATH.exists():
        raise ModelNotReady("Model not found. Run 'python -m ml.train' first.")
    bundle = joblib.load(MODEL_PATH)
    bundle.setdefault("all_models", {bundle["model_name"]: bundle["model"]})
    return bundle


def validate_payload(payload):
    if not isinstance(payload, dict):
        return {}, {"body": "Request body must be a JSON object."}

    clean, errors = {}, {}

    for field, (low, high) in NUMERIC_RANGES.items():
        try:
            value = float(payload.get(field))
        except (TypeError, ValueError):
            errors[field] = "Must be a number."
            continue
        if not low <= value <= high:
            errors[field] = f"Must be between {low} and {high}."
            continue
        clean[field] = value

    for field, options in CATEGORY_OPTIONS.items():
        value = payload.get(field)
        if value not in options:
            errors[field] = f"Must be one of: {', '.join(options)}."
            continue
        clean[field] = value

    return clean, errors


def _predict_one(model, row):
    frame = pd.DataFrame([row])[FEATURES]
    return max(float(model.predict(frame)[0]), 0.0)


def _age_curve(model, clean):
    current_year = date.today().year
    labels, values = [], []
    for age in range(CURVE_YEARS + 1):
        row = {**clean, "Year": float(current_year - age)}
        labels.append(str(age))
        values.append(round(_predict_one(model, row), 2))
    return {"labels": labels, "values": values}


def predict_price(payload):
    clean, errors = validate_payload(payload)
    if errors:
        raise ValidationError(errors)

    bundle = get_bundle()
    best = bundle["model_name"]
    comparison = {
        name: round(_predict_one(model, clean), 2)
        for name, model in bundle["all_models"].items()
    }

    return {
        "predicted_price_lakhs": comparison[best],
        "model": best,
        "comparison": comparison,
        "curve": _age_curve(bundle["model"], clean),
    }
