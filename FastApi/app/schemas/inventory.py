# =============================================
# INVENTORY SCHEMAS
# =============================================

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


# -------------------------------------------------
# ADD STOCK — inventory mein product add karna
# ya quantity badhana
# -------------------------------------------------
class InventoryAddRequest(BaseModel):
    warehouse_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, description="Stock quantity to add")


# -------------------------------------------------
# UPDATE STOCK — available quantity set karna
# -------------------------------------------------
class InventoryUpdateRequest(BaseModel):
    available_quantity: int = Field(ge=0)


# -------------------------------------------------
# RESPONSE
# -------------------------------------------------
class InventoryResponse(BaseModel):
    inventory_id: int
    warehouse_id: int
    product_id: int
    available_quantity: int
    reserved_quantity: int
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# -------------------------------------------------
# RESPONSE WITH DETAILS (product + warehouse info)
# -------------------------------------------------
class InventoryDetailResponse(BaseModel):
    inventory_id: int
    warehouse_id: int
    warehouse_name: str
    product_id: int
    product_name: str
    sku: str
    available_quantity: int
    reserved_quantity: int
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
