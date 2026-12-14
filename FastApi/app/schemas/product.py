# =============================================
# PRODUCT SCHEMAS
# =============================================

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from decimal import Decimal
from datetime import datetime


# -------------------------------------------------
# CREATE
# -------------------------------------------------
class ProductCreateRequest(BaseModel):
    sku: str = Field(min_length=1, max_length=100)
    product_name: str = Field(min_length=2, max_length=150)
    description: Optional[str] = None
    unit_price: Decimal = Field(ge=0, decimal_places=2)


# -------------------------------------------------
# UPDATE — partial update (sirf jo bhejo)
# -------------------------------------------------
class ProductUpdateRequest(BaseModel):
    product_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    description: Optional[str] = None
    unit_price: Optional[Decimal] = Field(default=None, ge=0, decimal_places=2)


# -------------------------------------------------
# RESPONSE
# -------------------------------------------------
class ProductResponse(BaseModel):
    product_id: int
    tenant_id: Optional[int] = None
    sku: str
    product_name: str
    description: Optional[str] = None
    unit_price: Decimal
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
