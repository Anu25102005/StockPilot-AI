
from ml.src.reorder_service import recommend_reorder


def test_sales_based_recommendation():

    recent_sales = [
        {
            "sale_date": "2026-12-23T10:00:00+00:00",
            "quantity_sold": 13
        }
    ]

    result = recommend_reorder(
        current_stock=12,
        reorder_level=15,
        recent_sales=recent_sales,
        forecast_days=7
    )

    assert result["total_units_sold_last_7_days"] == 13
    assert result["predicted_demand"] == 13
    assert result["target_stock"] == 28
    assert result["recommended_reorder_quantity"] == 16
    assert result["message"] == "Reorder required"


def test_safety_stock_fallback():

    result = recommend_reorder(
        current_stock=0,
        reorder_level=0,
        recent_sales=[],
        forecast_days=7
    )

    assert result["safety_stock"] == 5
    assert result["target_stock"] == 5
    assert result["recommended_reorder_quantity"] == 5
    assert result["recommendation_type"] == "Safety stock fallback"


def test_sufficient_stock():

    result = recommend_reorder(
        current_stock=25,
        reorder_level=5,
        recent_sales=[],
        forecast_days=7
    )

    assert result["recommended_reorder_quantity"] == 0
    assert result["message"] == "Stock is sufficient"


def test_negative_stock_is_rejected():

    try:
        recommend_reorder(
            current_stock=-1,
            reorder_level=5,
            recent_sales=[],
            forecast_days=7
        )
        assert False, "Expected ValueError"

    except ValueError:
        assert True


def test_invalid_forecast_days_are_rejected():

    try:
        recommend_reorder(
            current_stock=10,
            reorder_level=5,
            recent_sales=[],
            forecast_days=0
        )
        assert False, "Expected ValueError"

    except ValueError:
        assert True
