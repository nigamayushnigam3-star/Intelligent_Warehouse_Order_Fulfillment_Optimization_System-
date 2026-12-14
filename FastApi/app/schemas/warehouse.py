# =============================================
# WAREHOUSE SCHEMAS
# =============================================
# Request aur Response ke liye Pydantic models
# =============================================

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


# -------------------------------------------------
# CREATE — naya warehouse banana
# -------------------------------------------------
class WarehouseCreateRequest(BaseModel):
    warehouse_name: str = Field(min_length=2, max_length=150)
    address: Optional[str] = None


# -------------------------------------------------
# UPDATE — existing warehouse update karna
# Optional fields — sirf jo bhejo wahi update hoga
# -------------------------------------------------
class WarehouseUpdateRequest(BaseModel):
    warehouse_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    address: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(active|inactive)$")


# -------------------------------------------------
# RESPONSE — API se wapas aane wala data
# -------------------------------------------------
class WarehouseResponse(BaseModel):
    warehouse_id: int
    tenant_id: Optional[int] = None
    warehouse_name: str
    address: Optional[str] = None
    status: str
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
