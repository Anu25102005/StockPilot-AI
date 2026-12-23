import pandas as pd
import joblib
from pathlib import Path

# Locate the saved model
PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_ROOT / "ml" / "models" / "demand_forecasting_model.joblib"

# Load trained model
model = joblib.load(MODEL_PATH)


def predict_demand(product_name: str, last_sales: int, days: int = 7):

    if last_sales < 0:
        raise ValueError("last_sales cannot be negative")

    if days < 1 or days > 30:
        raise ValueError("days must be between 1 and 30")

    # Start from the last date in the sample dataset
    last_date = pd.Timestamp("2026-12-20")

    forecast = []
    previous_sales = last_sales

    for i in range(1, days + 1):

        forecast_date = last_date + pd.Timedelta(days=i)

        features = pd.DataFrame([{
            "day": forecast_date.day,
            "day_of_week": forecast_date.day_of_week,
            "month": forecast_date.month,
            "previous_day_sales": previous_sales
        }])

        prediction = model.predict(features)[0]
        prediction = max(0, round(prediction))

        forecast.append({
            "date": forecast_date.date().isoformat(),
            "predicted_demand": prediction
        })

        previous_sales = prediction

    return {
        "product_name": product_name,
        "forecast_days": days,
        "predictions": forecast,
        "total_predicted_demand": sum(
            item["predicted_demand"] for item in forecast
        )
    }