
from fastapi import FastAPI, HTTPException, Depends

from backend.app.schemas import (
    Product,
    ProductUpdate,
    Sale,
    Restock,
    DemandForecastRequest
)

from backend.app.database import supabase
from backend.app.auth import get_current_user, require_admin
from backend.app.auth_routes import router as auth_router

from ml.src.reorder_service import recommend_reorder
from ml.src.forecast_service import predict_demand


app = FastAPI(
    title="StockPilot AI",
    description="AI-Powered Inventory Intelligence Platform",
    version="1.0.0"
)

app.include_router(auth_router)


# ---------------- HOME & HEALTH ----------------

@app.get("/")
def home():
    return {
        "message": "Welcome to StockPilot AI",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "StockPilot AI"
    }


# ---------------- PRODUCT MANAGEMENT ----------------

@app.post("/products")
def add_product(
    product: Product,
    current_user: dict = Depends(require_admin)
):
    try:
        response = (
            supabase.table("products")
            .insert(product.model_dump())
            .execute()
        )

        return {
            "message": "Product added successfully",
            "product": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/products")
def get_products(
    current_user: dict = Depends(get_current_user)
):
    try:
        response = (
            supabase.table("products")
            .select("*")
            .execute()
        )

        return {
            "total_products": len(response.data),
            "products": response.data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/products/alerts/low-stock")
def get_low_stock_products(
    current_user: dict = Depends(get_current_user)
):
    try:
        response = (
            supabase.table("products")
            .select("*")
            .execute()
        )

        low_stock_products = []

        for product in response.data:
            if product["current_stock"] <= product["reorder_level"]:

                recommended_order = (
                    product["reorder_level"] * 2
                    - product["current_stock"]
                )

                low_stock_products.append({
                    **product,
                    "stock_status": "LOW STOCK",
                    "recommended_order_quantity": recommended_order
                })

        return {
            "total_low_stock_products": len(low_stock_products),
            "low_stock_products": low_stock_products
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/products/{product_id}")
def get_product(
    product_id: int,
    current_user: dict = Depends(get_current_user)
):
    try:
        response = (
            supabase.table("products")
            .select("*")
            .eq("product_id", product_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return response.data[0]

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/products/{product_id}")
def update_product(
    product_id: int,
    product: ProductUpdate,
    current_user: dict = Depends(require_admin)
):
    try:
        response = (
            supabase.table("products")
            .update(product.model_dump())
            .eq("product_id", product_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return {
            "message": "Product updated successfully",
            "product": response.data[0]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    current_user: dict = Depends(require_admin)
):
    try:
        response = (
            supabase.table("products")
            .delete()
            .eq("product_id", product_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return {
            "message": "Product deleted successfully",
            "deleted_product": response.data[0]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------------- SALES MANAGEMENT ----------------

@app.post("/sales")
def record_sale(
    sale: Sale,
    current_user: dict = Depends(get_current_user)
):
    try:
        product_response = (
            supabase.table("products")
            .select("*")
            .eq("product_id", sale.product_id)
            .execute()
        )

        if not product_response.data:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        product = product_response.data[0]

        if sale.quantity_sold > product["current_stock"]:
            raise HTTPException(
                status_code=400,
                detail="Insufficient stock"
            )

        total_amount = sale.quantity_sold * sale.unit_price

        sale_data = {
            "product_id": sale.product_id,
            "quantity_sold": sale.quantity_sold,
            "unit_price": sale.unit_price,
            "total_amount": total_amount
        }

        sale_response = (
            supabase.table("sales")
            .insert(sale_data)
            .execute()
        )

        new_stock = (
            product["current_stock"] - sale.quantity_sold
        )

        supabase.table("products").update(
            {"current_stock": new_stock}
        ).eq("product_id", sale.product_id).execute()

        return {
            "message": "Sale recorded successfully",
            "sale": sale_response.data[0],
            "remaining_stock": new_stock
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@app.get("/sales")
def get_sales(
    current_user: dict = Depends(get_current_user)
):
    try:
        # Fetch sales transactions
        sales_response = (
            supabase.table("sales")
            .select("*")
            .order("sale_date", desc=True)
            .execute()
        )

        # Fetch product information
        products_response = (
            supabase.table("products")
            .select("product_id, product_name")
            .execute()
        )

        # Create product ID to name mapping
        product_lookup = {
            product["product_id"]: product["product_name"]
            for product in products_response.data
        }

        # Attach product names to sales records
        sales = []

        for sale in sales_response.data:

            sale_record = dict(sale)

            sale_record["product_name"] = product_lookup.get(
                sale["product_id"],
                "Deleted Product"
            )

            sales.append(sale_record)

        return {
            "total_sales": len(sales),
            "sales": sales
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.get("/sales/analytics")
def get_sales_analytics(
    current_user: dict = Depends(get_current_user)
):
    try:
        response = (
            supabase.table("sales")
            .select("quantity_sold, total_amount")
            .execute()
        )

        sales = response.data

        total_transactions = len(sales)

        total_units_sold = sum(
            sale["quantity_sold"] for sale in sales
        )

        total_revenue = sum(
            float(sale["total_amount"]) for sale in sales
        )

        average_order_value = (
            total_revenue / total_transactions
            if total_transactions > 0
            else 0
        )

        return {
            "total_transactions": total_transactions,
            "total_units_sold": total_units_sold,
            "total_revenue": round(total_revenue, 2),
            "average_order_value": round(average_order_value, 2)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------------- RESTOCK MANAGEMENT ----------------

@app.post("/products/{product_id}/restock")
def restock_product(
    product_id: int,
    restock: Restock,
    current_user: dict = Depends(get_current_user)
):
    try:
        response = (
            supabase.table("products")
            .select("*")
            .eq("product_id", product_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        product = response.data[0]

        new_stock = (
            product["current_stock"] + restock.quantity
        )

        supabase.table("products").update(
            {"current_stock": new_stock}
        ).eq("product_id", product_id).execute()

        return {
            "message": "Stock restocked successfully",
            "product_id": product_id,
            "product_name": product["product_name"],
            "previous_stock": product["current_stock"],
            "added_quantity": restock.quantity,
            "new_stock": new_stock
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------------- INVENTORY DASHBOARD ----------------

@app.get("/dashboard/inventory")
def get_inventory_dashboard(
    current_user: dict = Depends(get_current_user)
):
    try:
        response = (
            supabase.table("products")
            .select("*")
            .execute()
        )

        products = response.data

        total_products = len(products)

        total_units = sum(
            product["current_stock"]
            for product in products
        )

        total_inventory_value = sum(
            product["current_stock"] * float(product["unit_price"])
            for product in products
        )

        low_stock_count = sum(
            1 for product in products
            if product["current_stock"] <= product["reorder_level"]
        )

        healthy_stock_count = (
            total_products - low_stock_count
        )

        return {
            "total_products": total_products,
            "total_units_in_stock": total_units,
            "total_inventory_value": round(total_inventory_value, 2),
            "low_stock_products": low_stock_count,
            "healthy_stock_products": healthy_stock_count
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------------- DEMAND FORECASTING ----------------

@app.post("/forecast/demand")
def forecast_product_demand(
    request: DemandForecastRequest,
    current_user: dict = Depends(get_current_user)
):
    try:
        return predict_demand(
            product_name=request.product_name,
            last_sales=request.last_sales,
            days=request.days
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



# ---------------- AI REORDER RECOMMENDATION ----------------

@app.get("/products/{product_id}/reorder-recommendation")
def get_reorder_recommendation(
    product_id: int,
    current_user: dict = Depends(get_current_user)
):
    try:
        # Fetch product details
        response = (
            supabase.table("products")
            .select("*")
            .eq("product_id", product_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        product = response.data[0]

        # Fetch sales history for this product
        sales_response = (
            supabase.table("sales")
            .select("quantity_sold, sale_date")
            .eq("product_id", product_id)
            .order("sale_date", desc=True)
            .execute()
        )

        recent_sales = sales_response.data or []

        # Generate recommendation using actual sales
        recommendation = recommend_reorder(
            current_stock=product["current_stock"],
            reorder_level=product["reorder_level"],
            recent_sales=recent_sales,
            forecast_days=7
        )

        return {
            "product_id": product_id,
            "product_name": product["product_name"],
            **recommendation
        }

    except HTTPException:
        raise

    except Exception as e:
        print("REORDER RECOMMENDATION ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Unable to generate reorder recommendation."
        )
