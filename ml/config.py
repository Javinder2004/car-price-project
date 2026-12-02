from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT_DIR / "data" / "car data.csv"
MODEL_DIR = ROOT_DIR / "models"
MODEL_PATH = MODEL_DIR / "car_price_model.joblib"
METRICS_PATH = MODEL_DIR / "metrics.json"
INSIGHTS_PATH = MODEL_DIR / "insights.json"
FRONTEND_DIR = ROOT_DIR / "frontend"

TARGET = "Selling_Price"
DROP_COLUMNS = ["Car_Name"]
NUMERIC_FEATURES = ["Year", "Present_Price", "Kms_Driven", "Owner"]
CATEGORICAL_FEATURES = ["Fuel_Type", "Seller_Type", "Transmission"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

RANDOM_STATE = 42
TEST_SIZE = 0.20
CV_FOLDS = 5
CURVE_YEARS = 10

NUMERIC_RANGES = {
    "Year": (1990, 2026),
    "Present_Price": (0.0, 200.0),
    "Kms_Driven": (0, 1_000_000),
    "Owner": (0, 10),
}

CATEGORY_OPTIONS = {
    "Fuel_Type": ["Petrol", "Diesel", "CNG"],
    "Seller_Type": ["Dealer", "Individual"],
    "Transmission": ["Manual", "Automatic"],
}
