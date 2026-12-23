
from pydantic import BaseModel, Field


class Product(BaseModel):
    product_name: str
    category: str
    current_stock: int = Field(ge=0)
    unit_price: float = Field(gt=0)
    reorder_level: int = Field(ge=0)


class ProductUpdate(BaseModel):
    product_name: str
    category: str
    current_stock: int = Field(ge=0)
    unit_price: float = Field(gt=0)
    reorder_level: int = Field(ge=0)

class Sale(BaseModel):
    product_id: int = Field(gt=0)
    quantity_sold: int = Field(gt=0)
    unit_price: float = Field(gt=0)
class Restock(BaseModel):
    quantity: int = Field(gt=0)
class DemandForecastRequest(BaseModel):
    product_name: str
    last_sales: int = Field(ge=0)
    days: int = Field(default=7, ge=1, le=30)