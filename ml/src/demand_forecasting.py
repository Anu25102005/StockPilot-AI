import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

import joblib
import os


# Load sales dataset
data = pd.read_csv("datasets/raw/sales_data.csv")

# Convert date column
data["date"] = pd.to_datetime(data["date"])

# Sort sales by date
data = data.sort_values("date")

# Display dataset information
print("Sales Dataset Loaded Successfully!")
print(data.head())

print("\nDataset Information:")
print(data.info())
# Feature Engineering

data["day"] = data["date"].dt.day
data["day_of_week"] = data["date"].dt.day_of_week
data["month"] = data["date"].dt.month

# Previous day sales
data["previous_day_sales"] = data["quantity_sold"].shift(1)

# Remove first row because it has no previous sales value
data = data.dropna()

print("\nFeatures Created Successfully!")
print(data.head())
print("\nFinal Dataset Shape:", data.shape)
# Select input features and target

features = [
    "day",
    "day_of_week",
    "month",
    "previous_day_sales"
]

X = data[features]
y = data["quantity_sold"]

# Split data into training and testing sets

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    shuffle=False
)

# Train Random Forest model

model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

print("\nModel Training Completed Successfully!")
# Model Evaluation

predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
mse = mean_squared_error(y_test, predictions)
rmse = np.sqrt(mse)
r2 = r2_score(y_test, predictions)

print("\nMODEL PERFORMANCE")
print("----------------------")
print("Mean Absolute Error:", round(mae, 2))
print("Mean Squared Error:", round(mse, 2))
print("Root Mean Squared Error:", round(rmse, 2))
print("R2 Score:", round(r2, 2))
# Save trained model

os.makedirs("ml/models", exist_ok=True)

joblib.dump(model, "ml/models/demand_forecasting_model.joblib")

print("\nModel Saved Successfully!")
# Predict next day's demand

latest_data = data.iloc[-1]

next_day = latest_data["date"] + pd.Timedelta(days=1)

next_features = pd.DataFrame([{
    "day": next_day.day,
    "day_of_week": next_day.day_of_week,
    "month": next_day.month,
    "previous_day_sales": latest_data["quantity_sold"]
}])

predicted_demand = model.predict(next_features)[0]

print("\nFUTURE DEMAND PREDICTION")
print("------------------------")
print("Product:", latest_data["product_name"])
print("Prediction Date:", next_day.date())
print("Predicted Sales:", max(0, round(predicted_demand)), "units")
# Generate 7-day demand forecast

forecast = []
previous_sales = latest_data["quantity_sold"]

for i in range(1, 8):

    forecast_date = latest_data["date"] + pd.Timedelta(days=i)

    future_features = pd.DataFrame([{
        "day": forecast_date.day,
        "day_of_week": forecast_date.day_of_week,
        "month": forecast_date.month,
        "previous_day_sales": previous_sales
    }])

    prediction = model.predict(future_features)[0]
    prediction = max(0, round(prediction))

    forecast.append({
        "date": forecast_date.date(),
        "predicted_demand": prediction
    })

    previous_sales = prediction

forecast_df = pd.DataFrame(forecast)

print("\n7-DAY DEMAND FORECAST")
print(forecast_df)

print(
    "\nTotal predicted demand:",
    forecast_df["predicted_demand"].sum(),
    "units"
)