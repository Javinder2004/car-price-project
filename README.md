# Car Price Predictor

An end-to-end machine learning project. It trains several regression models on used-car data, saves the best one, serves predictions through a Flask API, and provides a web frontend.

## Project structure

```
car-price-project/
├── data/                  # put "car data.csv" here
├── models/                # trained model and metrics (created by training)
├── ml/
│   ├── config.py          # paths, feature lists, valid input ranges
│   ├── pipeline.py        # preprocessing and model definitions
│   ├── train.py           # trains models, compares them, saves the best
│   └── predict.py         # input validation and prediction
├── backend/
│   └── app.py             # Flask API (also serves the frontend)
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/
│   └── test_api.py
└── requirements.txt
```

## Setup

1. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   ```

2. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `car data.csv` into the `data/` folder.

## Train the model

From the project root:

```bash
python -m ml.train
```

This removes duplicate rows, compares four regression models (Linear Regression, KNN, Decision Tree, SVR), selects the best one using cross-validated R² on the training data, refits all four on the full dataset, and saves:

- `models/car_price_model.joblib`
- `models/metrics.json`
- `models/insights.json`

Re-run this step whenever you change the data or the code.

## Run the app

```bash
python -m backend.app
```

Open http://127.0.0.1:5000 in your browser.

## API

| Method | Endpoint        | Description                                  |
|--------|-----------------|----------------------------------------------|
| GET    | `/api/health`   | Server status and whether the model is ready |
| GET    | `/api/options`  | Category options and numeric input ranges    |
| GET    | `/api/metrics`  | Model comparison results                     |
| GET    | `/api/insights` | Dataset statistics used for the charts       |
| POST   | `/api/predict`  | Predict price, all model estimates and age curve (JSON body) |

Example request:

```bash
curl -X POST http://127.0.0.1:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"Year": 2015, "Present_Price": 5.5, "Kms_Driven": 30000, "Owner": 0, "Fuel_Type": "Petrol", "Seller_Type": "Dealer", "Transmission": "Manual"}'
```

Example response:

```json
{"model": "Linear Regression", "predicted_price_lakhs": 3.42}
```

## Run the tests

```bash
pytest
```

## Features

- Dark and light theme toggle
- Price prediction with an animated result
- Comparison of all four models' estimates for the same car
- Estimated price by car age (depreciation curve)
- Market insights: price distribution, showroom vs selling price, averages by fuel, seller and year, and a correlation matrix
- Model performance chart and table
- One-click sample car

The charts load Chart.js from a CDN, so an internet connection is needed to see them.

## Notes

- Prices are in lakhs (the units of the original dataset).
- Only regression is covered by the app. The notebook's classification and clustering experiments can be added as separate modules later.
