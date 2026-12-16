# =============================================
# QUEUE SCHEMAS
# =============================================

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# Single order in the queue
class QueueItemResponse(BaseModel):
    order_id:         int
    status:           str
    priority:         int           # original priority
    effective_priority: int         # priority after aging applied
    waiting_minutes:  int           # kitni der se wait kar raha hai
    created_at:       Optional[datetime] = None


# Full queue response
class QueueResponse(BaseModel):
    total_orders:  int
    items:         list[QueueItemResponse]


# Manually bump priority of an order
class PriorityUpdateRequest(BaseModel):
    order_id: int
    new_priority: int
