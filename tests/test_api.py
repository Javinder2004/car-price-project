import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app import app
from ml.config import INSIGHTS_PATH, MODEL_PATH
from ml.predict import validate_payload

VALID = {
    "Year": 2015,
    "Present_Price": 5.5,
    "Kms_Driven": 30000,
    "Owner": 0,
    "Fuel_Type": "Petrol",
    "Seller_Type": "Dealer",
    "Transmission": "Manual",
}


def test_validate_accepts_valid_payload():
    clean, errors = validate_payload(VALID)
    assert errors == {}
    assert clean["Year"] == 2015.0


def test_validate_rejects_bad_category():
    _, errors = validate_payload({**VALID, "Fuel_Type": "Electric"})
    assert "Fuel_Type" in errors


def test_validate_rejects_out_of_range_number():
    _, errors = validate_payload({**VALID, "Year": 1800})
    assert "Year" in errors


def test_validate_rejects_missing_fields():
    _, errors = validate_payload({})
    assert len(errors) == 7


def test_health_endpoint():
    response = app.test_client().get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_index_page_served():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert b"CarValue AI" in response.data


def test_predict_rejects_invalid_input():
    response = app.test_client().post("/api/predict", json={**VALID, "Owner": 99})
    assert response.status_code == 400
    assert "Owner" in response.get_json()["details"]


@pytest.mark.skipif(not MODEL_PATH.exists(), reason="Train the model first with: python -m ml.train")
def test_predict_returns_price_comparison_and_curve():
    response = app.test_client().post("/api/predict", json=VALID)
    assert response.status_code == 200
    body = response.get_json()
    assert body["predicted_price_lakhs"] >= 0
    assert body["model"] in body["comparison"]
    assert len(body["curve"]["values"]) == len(body["curve"]["labels"])


@pytest.mark.skipif(not INSIGHTS_PATH.exists(), reason="Train the model first with: python -m ml.train")
def test_insights_endpoint():
    response = app.test_client().get("/api/insights")
    assert response.status_code == 200
    body = response.get_json()
    assert {"summary", "histogram", "scatter", "by_fuel", "correlation"} <= body.keys()
