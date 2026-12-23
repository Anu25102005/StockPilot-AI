import pytest
from unittest.mock import MagicMock

from ml.src import forecast_service


def test_predict_demand_success(monkeypatch):
    mock_model = MagicMock()
    mock_model.predict.side_effect = [[10.4], [12.6]]

    monkeypatch.setattr(forecast_service, "model", mock_model)

    result = forecast_service.predict_demand("Keyboard", 8, 2)

    assert result["product_name"] == "Keyboard"
    assert result["forecast_days"] == 2
    assert len(result["predictions"]) == 2
    assert result["predictions"][0]["predicted_demand"] == 10
    assert result["predictions"][1]["predicted_demand"] == 13
    assert result["total_predicted_demand"] == 23
    assert mock_model.predict.call_count == 2


def test_predict_demand_negative_prediction(monkeypatch):
    mock_model = MagicMock()
    mock_model.predict.return_value = [-5]

    monkeypatch.setattr(forecast_service, "model", mock_model)

    result = forecast_service.predict_demand("Mouse", 5, 1)

    assert result["predictions"][0]["predicted_demand"] == 0
    assert result["total_predicted_demand"] == 0


def test_predict_demand_negative_sales():
    with pytest.raises(ValueError, match="last_sales cannot be negative"):
        forecast_service.predict_demand("Keyboard", -1, 7)


@pytest.mark.parametrize("days", [0, 31])
def test_predict_demand_invalid_days(days):
    with pytest.raises(ValueError, match="days must be between 1 and 30"):
        forecast_service.predict_demand("Keyboard", 5, days)
