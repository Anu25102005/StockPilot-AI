
from fastapi.testclient import TestClient
from unittest.mock import MagicMock

from backend.app.main import app
from backend.app.auth import get_current_user


client = TestClient(app)


PRODUCT = {
    "product_id": 999,
    "product_name": "Test Keyboard",
    "category": "Electronics",
    "current_stock": 5,
    "unit_price": 1000,
    "reorder_level": 10
}


def mock_user(role="staff"):
    return {
        "id": "test-user",
        "email": "test@example.com",
        "role": role
    }


def test_get_products(monkeypatch):

    app.dependency_overrides[get_current_user] = (
        lambda: mock_user()
    )

    mock_response = MagicMock()
    mock_response.data = [PRODUCT]

    mock_table = MagicMock()
    mock_table.select.return_value.execute.return_value = mock_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.get("/products")

        assert response.status_code == 200
        assert response.json()["total_products"] == 1
        assert response.json()["products"][0]["product_name"] == "Test Keyboard"

    finally:
        app.dependency_overrides.clear()


def test_low_stock_alert(monkeypatch):

    app.dependency_overrides[get_current_user] = (
        lambda: mock_user()
    )

    mock_response = MagicMock()
    mock_response.data = [PRODUCT]

    mock_table = MagicMock()
    mock_table.select.return_value.execute.return_value = mock_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.get("/products/alerts/low-stock")

        assert response.status_code == 200

        result = response.json()

        assert result["total_low_stock_products"] == 1
        assert result["low_stock_products"][0]["stock_status"] == "LOW STOCK"
        assert result["low_stock_products"][0]["recommended_order_quantity"] == 15

    finally:
        app.dependency_overrides.clear()


def test_get_product_by_id(monkeypatch):

    app.dependency_overrides[get_current_user] = (
        lambda: mock_user()
    )

    mock_response = MagicMock()
    mock_response.data = [PRODUCT]

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value = (
        mock_response
    )

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.get("/products/999")

        assert response.status_code == 200
        assert response.json()["product_id"] == 999

    finally:
        app.dependency_overrides.clear()


def test_product_not_found(monkeypatch):

    app.dependency_overrides[get_current_user] = (
        lambda: mock_user()
    )

    mock_response = MagicMock()
    mock_response.data = []

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value = (
        mock_response
    )

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.get("/products/999")

        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"

    finally:
        app.dependency_overrides.clear()


def test_admin_can_update_product(monkeypatch):

    app.dependency_overrides[get_current_user] = (
        lambda: mock_user("admin")
    )

    updated_product = {
        **PRODUCT,
        "current_stock": 20
    }

    mock_response = MagicMock()
    mock_response.data = [updated_product]

    mock_table = MagicMock()
    mock_table.update.return_value.eq.return_value.execute.return_value = (
        mock_response
    )

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.put(
            "/products/999",
            json={
                "product_name": "Test Keyboard",
                "category": "Electronics",
                "current_stock": 20,
                "unit_price": 1000,
                "reorder_level": 10
            }
        )

        assert response.status_code == 200
        assert response.json()["product"]["current_stock"] == 20

    finally:
        app.dependency_overrides.clear()


def test_admin_can_delete_product(monkeypatch):

    app.dependency_overrides[get_current_user] = (
        lambda: mock_user("admin")
    )

    mock_response = MagicMock()
    mock_response.data = [PRODUCT]

    mock_table = MagicMock()
    mock_table.delete.return_value.eq.return_value.execute.return_value = (
        mock_response
    )

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.delete("/products/999")

        assert response.status_code == 200
        assert response.json()["message"] == "Product deleted successfully"

    finally:
        app.dependency_overrides.clear()

def test_restock_product_success(monkeypatch):
    app.dependency_overrides[get_current_user] = (
        lambda: mock_user()
    )

    mock_response = MagicMock()
    mock_response.data = [PRODUCT]

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value = mock_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.post(
            "/products/999/restock",
            json={"quantity": 10}
        )

        assert response.status_code == 200
        assert response.json()["previous_stock"] == 5
        assert response.json()["added_quantity"] == 10
        assert response.json()["new_stock"] == 15

    finally:
        app.dependency_overrides.clear()


def test_restock_product_not_found(monkeypatch):
    app.dependency_overrides[get_current_user] = (
        lambda: mock_user()
    )

    mock_response = MagicMock()
    mock_response.data = []

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value = mock_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.post(
            "/products/999/restock",
            json={"quantity": 10}
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"

    finally:
        app.dependency_overrides.clear()
