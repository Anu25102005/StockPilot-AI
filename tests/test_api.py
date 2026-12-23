
from fastapi.testclient import TestClient
from unittest.mock import MagicMock

from backend.app.main import app
from backend.app.auth import get_current_user


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200


def test_products_require_authentication():
    response = client.get("/products")
    assert response.status_code == 401


def test_sales_require_authentication():
    response = client.get("/sales")
    assert response.status_code == 401


def test_dashboard_requires_authentication():
    response = client.get("/dashboard/inventory")
    assert response.status_code == 401


def test_staff_can_view_products(monkeypatch):

    app.dependency_overrides[get_current_user] = lambda: {
        "id": "test-staff-id",
        "email": "staff@example.com",
        "role": "staff"
    }

    mock_response = MagicMock()
    mock_response.data = []

    mock_table = MagicMock()
    mock_table.select.return_value.execute.return_value = mock_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda table_name: mock_table
    )

    try:
        response = client.get("/products")

        assert response.status_code == 200
        assert response.json()["total_products"] == 0

    finally:
        app.dependency_overrides.clear()


def test_staff_cannot_create_products():

    app.dependency_overrides[get_current_user] = lambda: {
        "id": "test-staff-id",
        "email": "staff@example.com",
        "role": "staff"
    }

    try:
        response = client.post(
            "/products",
            json={
                "product_name": "Test Product",
                "category": "Electronics",
                "current_stock": 10,
                "unit_price": 100,
                "reorder_level": 5
            }
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "Admin access required."

    finally:
        app.dependency_overrides.clear()


def test_admin_can_create_products(monkeypatch):

    app.dependency_overrides[get_current_user] = lambda: {
        "id": "test-admin-id",
        "email": "admin@example.com",
        "role": "admin"
    }

    mock_product = {
        "product_id": 999,
        "product_name": "Test Product",
        "category": "Electronics",
        "current_stock": 10,
        "unit_price": 100,
        "reorder_level": 5
    }

    mock_response = MagicMock()
    mock_response.data = [mock_product]

    mock_table = MagicMock()
    mock_table.insert.return_value.execute.return_value = mock_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda table_name: mock_table
    )

    try:
        response = client.post(
            "/products",
            json={
                "product_name": "Test Product",
                "category": "Electronics",
                "current_stock": 10,
                "unit_price": 100,
                "reorder_level": 5
            }
        )

        assert response.status_code == 200
        assert response.json()["product"]["product_id"] == 999

    finally:
        app.dependency_overrides.clear()

def test_inventory_dashboard(monkeypatch):
    app.dependency_overrides[get_current_user] = (
        lambda: mock_user()
    )

    mock_response = MagicMock()
    mock_response.data = [
        {
            "product_id": 1,
            "product_name": "Keyboard",
            "current_stock": 10,
            "unit_price": 1000,
            "reorder_level": 5
        },
        {
            "product_id": 2,
            "product_name": "Mouse",
            "current_stock": 3,
            "unit_price": 500,
            "reorder_level": 5
        }
    ]

    mock_table = MagicMock()
    mock_table.select.return_value.execute.return_value = mock_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.get("/dashboard/inventory")

        assert response.status_code == 200

        result = response.json()

        assert result["total_products"] == 2
        assert result["total_units_in_stock"] == 13
        assert result["total_inventory_value"] == 11500
        assert result["low_stock_products"] == 1
        assert result["healthy_stock_products"] == 1

    finally:
        app.dependency_overrides.clear()


def test_inventory_dashboard_empty(monkeypatch):
    app.dependency_overrides[get_current_user] = (
        lambda: mock_user()
    )

    mock_response = MagicMock()
    mock_response.data = []

    mock_table = MagicMock()
    mock_table.select.return_value.execute.return_value = mock_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.get("/dashboard/inventory")

        assert response.status_code == 200
        assert response.json()["total_products"] == 0
        assert response.json()["total_units_in_stock"] == 0
        assert response.json()["total_inventory_value"] == 0

    finally:
        app.dependency_overrides.clear()



def mock_user():
    return {
        "id": "test-user",
        "email": "test@example.com",
        "role": "staff"
    }


def test_demand_forecast_success(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    def mock_forecast(product_name, last_sales, days):
        return {
            "product_name": product_name,
            "forecast_days": days,
            "predictions": [
                {"date": "2026-12-21", "predicted_demand": 10}
            ],
            "total_predicted_demand": 10
        }

    monkeypatch.setattr(
        "backend.app.main.predict_demand",
        mock_forecast
    )

    try:
        response = client.post(
            "/forecast/demand",
            json={
                "product_name": "Keyboard",
                "last_sales": 8,
                "days": 1
            }
        )

        assert response.status_code == 200
        assert response.json()["product_name"] == "Keyboard"
        assert response.json()["total_predicted_demand"] == 10

    finally:
        app.dependency_overrides.clear()


def test_demand_forecast_value_error(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    def mock_forecast(**kwargs):
        raise ValueError("Forecast validation failed")

    monkeypatch.setattr(
        "backend.app.main.predict_demand",
        mock_forecast
    )

    try:
        response = client.post(
            "/forecast/demand",
            json={
                "product_name": "Keyboard",
                "last_sales": 8,
                "days": 7
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Forecast validation failed"

    finally:
        app.dependency_overrides.clear()


def test_demand_forecast_server_error(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    def mock_forecast(**kwargs):
        raise Exception("Model prediction failed")

    monkeypatch.setattr(
        "backend.app.main.predict_demand",
        mock_forecast
    )

    try:
        response = client.post(
            "/forecast/demand",
            json={
                "product_name": "Keyboard",
                "last_sales": 8,
                "days": 7
            }
        )

        assert response.status_code == 500
        assert response.json()["detail"] == "Model prediction failed"

    finally:
        app.dependency_overrides.clear()



def test_reorder_recommendation_success(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    product_response = MagicMock()
    product_response.data = [{
        "product_id": 999,
        "product_name": "Test Keyboard",
        "current_stock": 5,
        "reorder_level": 10
    }]

    sales_response = MagicMock()
    sales_response.data = []

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value = product_response
    mock_table.select.return_value.eq.return_value.order.return_value.execute.return_value = sales_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    monkeypatch.setattr(
        "backend.app.main.recommend_reorder",
        lambda **kwargs: {
            "recommended_reorder_quantity": 5,
            "message": "Reorder required"
        }
    )

    try:
        response = client.get(
            "/products/999/reorder-recommendation"
        )

        assert response.status_code == 200
        assert response.json()["product_name"] == "Test Keyboard"
        assert response.json()["recommended_reorder_quantity"] == 5

    finally:
        app.dependency_overrides.clear()


def test_reorder_recommendation_product_not_found(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    mock_response = MagicMock()
    mock_response.data = []

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value = mock_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.get(
            "/products/999/reorder-recommendation"
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"

    finally:
        app.dependency_overrides.clear()


def test_reorder_recommendation_server_error(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    def mock_table(name):
        raise Exception("Database connection failed")

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        mock_table
    )

    try:
        response = client.get(
            "/products/999/reorder-recommendation"
        )

        assert response.status_code == 500
        assert response.json()["detail"] == "Unable to generate reorder recommendation."

    finally:
        app.dependency_overrides.clear()


# ==========================================
# ADDITIONAL API ERROR-HANDLING TESTS
# ==========================================

def test_add_product_database_error(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: {
        "id": "admin", "email": "admin@example.com", "role": "admin"
    }

    def fail_table(name):
        raise Exception("Database unavailable")

    monkeypatch.setattr("backend.app.main.supabase.table", fail_table)

    try:
        response = client.post("/products", json={
            "product_name": "Test",
            "category": "Electronics",
            "current_stock": 10,
            "unit_price": 100,
            "reorder_level": 5
        })
        assert response.status_code == 500
        assert response.json()["detail"] == "Database unavailable"
    finally:
        app.dependency_overrides.clear()


def test_get_products_database_error(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    def fail_table(name):
        raise Exception("Database unavailable")

    monkeypatch.setattr("backend.app.main.supabase.table", fail_table)

    try:
        response = client.get("/products")
        assert response.status_code == 500
    finally:
        app.dependency_overrides.clear()


def test_get_product_not_found(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value.data = []

    monkeypatch.setattr("backend.app.main.supabase.table", lambda name: mock_table)

    try:
        response = client.get("/products/999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"
    finally:
        app.dependency_overrides.clear()


def test_update_product_not_found(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: {
        "id": "admin", "email": "admin@example.com", "role": "admin"
    }

    mock_table = MagicMock()
    mock_table.update.return_value.eq.return_value.execute.return_value.data = []

    monkeypatch.setattr("backend.app.main.supabase.table", lambda name: mock_table)

    try:
        response = client.put("/products/999", json={
            "product_name": "Updated",
            "category": "Electronics",
            "current_stock": 10,
            "unit_price": 100,
            "reorder_level": 5
        })
        assert response.status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_delete_product_not_found(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: {
        "id": "admin", "email": "admin@example.com", "role": "admin"
    }

    mock_table = MagicMock()
    mock_table.delete.return_value.eq.return_value.execute.return_value.data = []

    monkeypatch.setattr("backend.app.main.supabase.table", lambda name: mock_table)

    try:
        response = client.delete("/products/999")
        assert response.status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_get_sales_database_error(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    def fail_table(name):
        raise Exception("Sales database unavailable")

    monkeypatch.setattr("backend.app.main.supabase.table", fail_table)

    try:
        response = client.get("/sales")
        assert response.status_code == 500
    finally:
        app.dependency_overrides.clear()


def test_sales_analytics_database_error(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    def fail_table(name):
        raise Exception("Analytics database unavailable")

    monkeypatch.setattr("backend.app.main.supabase.table", fail_table)

    try:
        response = client.get("/sales/analytics")
        assert response.status_code == 500
    finally:
        app.dependency_overrides.clear()


def test_inventory_dashboard_database_error(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: mock_user()

    def fail_table(name):
        raise Exception("Inventory database unavailable")

    monkeypatch.setattr("backend.app.main.supabase.table", fail_table)

    try:
        response = client.get("/dashboard/inventory")
        assert response.status_code == 500
    finally:
        app.dependency_overrides.clear()
