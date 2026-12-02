import numpy as np

from ml.config import NUMERIC_FEATURES, TARGET


def _group_average(df, column):
    grouped = df.groupby(column)[TARGET].agg(["mean", "count"])
    return {
        "labels": [str(k) for k in grouped.index],
        "avg_price": [round(float(v), 2) for v in grouped["mean"]],
        "count": [int(v) for v in grouped["count"]],
    }


def compute_insights(df):
    prices = df[TARGET]

    counts, edges = np.histogram(prices, bins=12)
    histogram = {
        "labels": [f"{edges[i]:.1f}-{edges[i + 1]:.1f}" for i in range(len(counts))],
        "counts": [int(c) for c in counts],
    }

    sample = df.sample(n=min(len(df), 250), random_state=42)
    scatter = [
        {"x": round(float(x), 2), "y": round(float(y), 2)}
        for x, y in zip(sample["Present_Price"], sample[TARGET])
    ]

    yearly = df.groupby("Year")[TARGET].mean().round(2)

    corr_columns = NUMERIC_FEATURES + [TARGET]
    corr = df[corr_columns].corr().round(3)

    return {
        "summary": {
            "rows": int(len(df)),
            "avg_price": round(float(prices.mean()), 2),
            "median_price": round(float(prices.median()), 2),
            "max_price": round(float(prices.max()), 2),
            "min_price": round(float(prices.min()), 2),
            "avg_kms": round(float(df["Kms_Driven"].mean()), 0),
        },
        "histogram": histogram,
        "scatter": scatter,
        "by_fuel": _group_average(df, "Fuel_Type"),
        "by_seller": _group_average(df, "Seller_Type"),
        "by_transmission": _group_average(df, "Transmission"),
        "yearly": {
            "labels": [str(y) for y in yearly.index],
            "avg_price": [float(v) for v in yearly.values],
        },
        "correlation": {
            "labels": corr_columns,
            "matrix": corr.values.tolist(),
        },
    }
