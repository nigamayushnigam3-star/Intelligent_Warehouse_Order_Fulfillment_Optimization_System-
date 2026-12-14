# =============================================
# RESERVATION SCHEMAS
# =============================================

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


# Reserve stock request
class ReservationRequest(BaseModel):
    order_id:     int = Field(gt=0)
    warehouse_id: int = Field(gt=0)


# Single reservation row response
class ReservationResponse(BaseModel):
    reservation_id:    int
    order_id:          int
    inventory_id:      int
    warehouse_id:      int
    reserved_quantity: int
    status:            str
    created_at:        Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# Full reservation status response (all rows for an order)
class ReservationStatusResponse(BaseModel):
    order_id:          int
    warehouse_id:      int
    status:            str           # active / released / cancelled
    total_reservations: int
    items:             list[ReservationResponse]
