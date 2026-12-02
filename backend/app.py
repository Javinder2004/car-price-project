import json
import sys
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ml.config import (
    CATEGORY_OPTIONS,
    FRONTEND_DIR,
    INSIGHTS_PATH,
    METRICS_PATH,
    MODEL_PATH,
    NUMERIC_RANGES,
)
from ml.predict import ModelNotReady, ValidationError, predict_price

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")


@app.errorhandler(ModelNotReady)
def model_not_ready(err):
    return jsonify(error=str(err)), 503


@app.errorhandler(ValidationError)
def invalid_input(err):
    return jsonify(error="Invalid input", details=err.errors), 400


@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/api/health")
def health():
    return jsonify(status="ok", model_ready=MODEL_PATH.exists())


@app.get("/api/options")
def options():
    return jsonify(
        categories=CATEGORY_OPTIONS,
        numeric_ranges={
            field: {"min": low, "max": high}
            for field, (low, high) in NUMERIC_RANGES.items()
        },
    )


@app.get("/api/metrics")
def metrics():
    if not METRICS_PATH.exists():
        return jsonify(error="Metrics not found. Run 'python -m ml.train' first."), 503
    return jsonify(json.loads(METRICS_PATH.read_text()))


@app.get("/api/insights")
def insights():
    if not INSIGHTS_PATH.exists():
        return jsonify(error="Insights not found. Run 'python -m ml.train' first."), 503
    return jsonify(json.loads(INSIGHTS_PATH.read_text()))


@app.post("/api/predict")
def predict():
    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify(error="Request body must be valid JSON."), 400
    return jsonify(predict_price(payload))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
