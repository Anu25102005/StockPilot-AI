def recommend_reorder(
    current_stock: int,
    reorder_level: int,
    predicted_demand: int
):
    if current_stock < 0:
        raise ValueError("Current stock cannot be negative")

    if reorder_level < 0:
        raise ValueError("Reorder level cannot be negative")

    if predicted_demand < 0:
        raise ValueError("Predicted demand cannot be negative")

    required_stock = reorder_level + predicted_demand

    reorder_quantity = max(
        0,
        required_stock - current_stock
    )

    return {
        "current_stock": current_stock,
        "reorder_level": reorder_level,
        "predicted_demand": predicted_demand,
        "recommended_reorder_quantity": reorder_quantity,
        "message": (
            "Reorder required"
            if reorder_quantity > 0
            else "Stock is sufficient"
        )
    }