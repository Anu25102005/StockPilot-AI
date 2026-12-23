
from fastapi.testclient import TestClient
from unittest.mock import MagicMock

from backend.app.main import app
from backend.app.auth import get_current_user


client = TestClient(app)


PRODUCT = {
    "product_id": 999,
    "product_name": "Test Keyboard",
    "category": "Electronics",
    "current_stock": 20,
    "unit_price": 1000,
    "reorder_level": 5
}


SALE = {
    "product_id": 999,
    "quantity_sold": 5,
    "unit_price": 1000
}


def mock_user():
    return {
        "id": "test-user",
        "email": "test@example.com",
        "role": "staff"
    }


def setup_user():
    app.dependency_overrides[get_current_user] = (
        lambda: mock_user()
    )


def test_record_sale_success(monkeypatch):
    setup_user()

    product_response = MagicMock()
    product_response.data = [PRODUCT]

    sale_response = MagicMock()
    sale_response.data = [{
        **SALE,
        "total_amount": 5000
    }]

    mock_table = MagicMock()

    mock_table.select.return_value.eq.return_value.execute.return_value = (
        product_response
    )

    mock_table.insert.return_value.execute.return_value = (
        sale_response
    )

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.post("/sales", json=SALE)

        assert response.status_code == 200
        assert response.json()["message"] == "Sale recorded successfully"
        assert response.json()["remaining_stock"] == 15
        assert response.json()["sale"]["total_amount"] == 5000

    finally:
        app.dependency_overrides.clear()


def test_record_sale_insufficient_stock(monkeypatch):
    setup_user()

    product = {
        **PRODUCT,
        "current_stock": 2
    }

    product_response = MagicMock()
    product_response.data = [product]

    mock_table = MagicMock()

    mock_table.select.return_value.eq.return_value.execute.return_value = (
        product_response
    )

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.post("/sales", json=SALE)

        assert response.status_code == 400
        assert response.json()["detail"] == "Insufficient stock"

    finally:
        app.dependency_overrides.clear()


def test_record_sale_product_not_found(monkeypatch):
    setup_user()

    product_response = MagicMock()
    product_response.data = []

    mock_table = MagicMock()

    mock_table.select.return_value.eq.return_value.execute.return_value = (
        product_response
    )

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.post("/sales", json=SALE)

        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"

    finally:
        app.dependency_overrides.clear()

def test_get_sales_with_product_names(monkeypatch):
    setup_user()

    sales_response = MagicMock()
    sales_response.data = [
        {
            "product_id": 999,
            "quantity_sold": 5,
            "total_amount": 5000
        }
    ]

    products_response = MagicMock()
    products_response.data = [
        {
            "product_id": 999,
            "product_name": "Test Keyboard"
        }
    ]

    mock_sales_table = MagicMock()
    mock_sales_table.select.return_value.order.return_value.execute.return_value = (
        sales_response
    )

    mock_products_table = MagicMock()
    mock_products_table.select.return_value.execute.return_value = (
        products_response
    )

    def mock_table(name):
        if name == "sales":
            return mock_sales_table
        return mock_products_table

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        mock_table
    )

    try:
        response = client.get("/sales")

        assert response.status_code == 200
        assert response.json()["total_sales"] == 1
        assert response.json()["sales"][0]["product_name"] == "Test Keyboard"

    finally:
        app.dependency_overrides.clear()


def test_get_sales_deleted_product(monkeypatch):
    setup_user()

    sales_response = MagicMock()
    sales_response.data = [
        {
            "product_id": 999,
            "quantity_sold": 2,
            "total_amount": 2000
        }
    ]

    products_response = MagicMock()
    products_response.data = []

    mock_sales_table = MagicMock()
    mock_sales_table.select.return_value.order.return_value.execute.return_value = (
        sales_response
    )

    mock_products_table = MagicMock()
    mock_products_table.select.return_value.execute.return_value = (
        products_response
    )

    def mock_table(name):
        if name == "sales":
            return mock_sales_table
        return mock_products_table

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        mock_table
    )

    try:
        response = client.get("/sales")

        assert response.status_code == 200
        assert response.json()["sales"][0]["product_name"] == "Deleted Product"

    finally:
        app.dependency_overrides.clear()


def test_sales_analytics(monkeypatch):
    setup_user()

    sales_response = MagicMock()
    sales_response.data = [
        {"quantity_sold": 5, "total_amount": 5000},
        {"quantity_sold": 3, "total_amount": 3000}
    ]

    mock_table = MagicMock()
    mock_table.select.return_value.execute.return_value = sales_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.get("/sales/analytics")

        assert response.status_code == 200

        result = response.json()

        assert result["total_transactions"] == 2
        assert result["total_units_sold"] == 8
        assert result["total_revenue"] == 8000
        assert result["average_order_value"] == 4000

    finally:
        app.dependency_overrides.clear()


def test_sales_analytics_empty_data(monkeypatch):
    setup_user()

    sales_response = MagicMock()
    sales_response.data = []

    mock_table = MagicMock()
    mock_table.select.return_value.execute.return_value = sales_response

    monkeypatch.setattr(
        "backend.app.main.supabase.table",
        lambda name: mock_table
    )

    try:
        response = client.get("/sales/analytics")

        assert response.status_code == 200

        result = response.json()

        assert result["total_transactions"] == 0
        assert result["total_units_sold"] == 0
        assert result["total_revenue"] == 0
        assert result["average_order_value"] == 0

    finally:
        app.dependency_overrides.clear()
