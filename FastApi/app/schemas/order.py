# =============================================
# ORDER SCHEMAS
# =============================================

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from decimal import Decimal
from datetime import datetime


# -------------------------------------------------
# Single order item (create karte waqt)
# -------------------------------------------------
class OrderItemRequest(BaseModel):
    product_id: int   = Field(gt=0)
    quantity:   int   = Field(gt=0)


# -------------------------------------------------
# CREATE ORDER REQUEST
# Customer yeh bhejta hai
# -------------------------------------------------
class OrderCreateRequest(BaseModel):
    idempotency_key:      str            = Field(min_length=1, max_length=150)
    warehouse_id:         Optional[int]  = Field(default=None, gt=0)
    delivery_location_id: Optional[int]  = Field(default=None, gt=0)  # existing location id
    customer_address:     Optional[str]  = Field(default=None, description="Customer delivery address — auto-creates a route location")
    items:                list[OrderItemRequest] = Field(min_length=1)
    priority:             Optional[int]  = Field(default=0, ge=0)


# -------------------------------------------------
# STATUS UPDATE REQUEST
# Admin / Warehouse Manager status change karte hain
# -------------------------------------------------
class OrderStatusUpdateRequest(BaseModel):
    status: str = Field(
        description="New status: confirmed / processing / shipped / delivered / cancelled"
    )


# -------------------------------------------------
# ORDER ITEM RESPONSE
# -------------------------------------------------
class OrderItemResponse(BaseModel):
    order_item_id: int
    product_id:    int
    product_name:  str = ""    # product ka naam
    quantity:      int
    unit_price:    Decimal

    model_config = ConfigDict(from_attributes=True)


# -------------------------------------------------
# ORDER EVENT RESPONSE
# -------------------------------------------------
class OrderEventResponse(BaseModel):
    event_id:    int
    event_type:  str
    description: Optional[str] = None
    created_at:  Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# -------------------------------------------------
# ORDER RESPONSE (simple — list mein use hoga)
# -------------------------------------------------
class OrderResponse(BaseModel):
    order_id:        int
    user_id:         int
    warehouse_id:    Optional[int] = None
    status:          str
    priority:        int
    idempotency_key: Optional[str] = None
    created_at:      Optional[datetime] = None
    updated_at:      Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# -------------------------------------------------
# ORDER DETAIL RESPONSE (single order — items + events)
# -------------------------------------------------
class OrderDetailResponse(BaseModel):
    order_id:        int
    user_id:         int
    warehouse_id:    Optional[int] = None
    status:          str
    priority:        int
    idempotency_key: Optional[str] = None
    created_at:      Optional[datetime] = None
    updated_at:      Optional[datetime] = None
    items:           list[OrderItemResponse]  = []
    events:          list[OrderEventResponse] = []

    model_config = ConfigDict(from_attributes=True)
