# =============================================
# PAYMENT SCHEMAS
# =============================================

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from decimal import Decimal
from datetime import datetime


# Payment simulate karne ke liye request
class PaymentSimulateRequest(BaseModel):
    order_id:  int   = Field(gt=0)
    result:    str   = Field(description="success or failure")
    # Optional amount — nahi diya to order items se calculate hoga


# Payment response
class PaymentResponse(BaseModel):
    payment_id:            int
    order_id:              int
    amount:                Decimal
    status:                str        # success / failed / pending
    transaction_reference: Optional[str] = None
    created_at:            Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# Payment simulate ka full result
class PaymentSimulateResponse(BaseModel):
    payment:       PaymentResponse
    order_status:  str            # confirmed ya cancelled
    message:       str
    success:       bool


# Reservation expiry check response
class ExpiryCheckResponse(BaseModel):
    checked:       int   # kitne reservations check kiye
    expired:       int   # kitne expire hue
    message:       str
