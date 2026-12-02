import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score, train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ml.config import (
    CV_FOLDS,
    DATA_PATH,
    DROP_COLUMNS,
    FEATURES,
    INSIGHTS_PATH,
    METRICS_PATH,
    MODEL_DIR,
    MODEL_PATH,
    RANDOM_STATE,
    TARGET,
    TEST_SIZE,
)
from ml.insights import compute_insights
from ml.pipeline import build_models, build_pipeline


def load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Place 'car data.csv' in the data folder."
        )
    df = pd.read_csv(DATA_PATH).drop_duplicates().reset_index(drop=True)
    return df.drop(columns=DROP_COLUMNS)


def train():
    df = load_data()
    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )

    rows = []
    cv_scores = {}
    for name, estimator in build_models().items():
        pipe = build_pipeline(estimator)
        cv_scores[name] = float(
            cross_val_score(pipe, X_train, y_train, cv=CV_FOLDS, scoring="r2").mean()
        )
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        rows.append({
            "Model": name,
            "MAE": float(mean_absolute_error(y_test, pred)),
            "MSE": float(mean_squared_error(y_test, pred)),
            "RMSE": float(np.sqrt(mean_squared_error(y_test, pred))),
            "R2 Score": float(r2_score(y_test, pred)),
            "CV R2 (train)": cv_scores[name],
        })

    best_name = max(cv_scores, key=cv_scores.get)

    fitted_models = {}
    for name, estimator in build_models().items():
        fitted_models[name] = build_pipeline(estimator).fit(X, y)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": fitted_models[best_name],
            "all_models": fitted_models,
            "features": FEATURES,
            "model_name": best_name,
        },
        MODEL_PATH,
    )

    metrics = {
        "best_model": best_name,
        "dataset_rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "results": rows,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2))
    INSIGHTS_PATH.write_text(json.dumps(compute_insights(df), indent=2))

    print(pd.DataFrame(rows).round(4).to_string(index=False))
    print(f"\nBest model: {best_name}")
    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved metrics to {METRICS_PATH}")
    print(f"Saved insights to {INSIGHTS_PATH}")


if __name__ == "__main__":
    train()
