
from datetime import datetime, timedelta, timezone


def recommend_reorder(
    current_stock: int,
    reorder_level: int,
    recent_sales: list,
    forecast_days: int = 7,
    safety_stock: int = 5
):
    if current_stock < 0:
        raise ValueError("Current stock cannot be negative")

    if reorder_level < 0:
        raise ValueError("Reorder level cannot be negative")

    if forecast_days <= 0:
        raise ValueError("Forecast days must be positive")

    if safety_stock < 0:
        raise ValueError("Safety stock cannot be negative")

    today = datetime.now(timezone.utc).date()
    start_date = today - timedelta(days=7)

    total_units_sold = 0

    for sale in recent_sales:
        raw_date = sale["sale_date"]

        sale_date = datetime.fromisoformat(
            raw_date.replace("Z", "+00:00")
        ).date()

        if start_date <= sale_date <= today:
            total_units_sold += int(sale["quantity_sold"])

    average_daily_sales = total_units_sold / 7

    predicted_demand = round(
        average_daily_sales * forecast_days
    )

    if total_units_sold == 0:
        target_stock = max(reorder_level, safety_stock)
        recommendation_type = "Safety stock fallback"
    else:
        target_stock = reorder_level + predicted_demand
        recommendation_type = "Sales-based recommendation"

    reorder_quantity = max(
        0,
        target_stock - current_stock
    )

    return {
        "current_stock": current_stock,
        "reorder_level": reorder_level,
        "total_units_sold_last_7_days": total_units_sold,
        "average_daily_sales": round(average_daily_sales, 2),
        "forecast_days": forecast_days,
        "predicted_demand": predicted_demand,
        "safety_stock": safety_stock,
        "target_stock": target_stock,
        "recommendation_type": recommendation_type,
        "recommended_reorder_quantity": reorder_quantity,
        "message": (
            "Reorder required"
            if reorder_quantity > 0
            else "Stock is sufficient"
        )
    }
