# =============================================
# QUEUE API ROUTER
# =============================================
# Endpoints:
#   GET   /queue/           → Full priority queue (sorted)
#   PATCH /queue/priority   → Manually update order priority
#
# Auth: Admin / Warehouse Manager
# =============================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.schemas.queue import QueueResponse, PriorityUpdateRequest
from app.services.queue_service import get_queue, update_priority
from app.api.dependencies import require_roles

router = APIRouter(
    prefix="/queue",
    tags=["Queue"]
)


# -------------------------------------------------
# GET PRIORITY QUEUE
# GET /queue/
# Returns all pending/confirmed orders sorted by
# effective priority (original + aging bonus)
# -------------------------------------------------
@router.get(
    "/",
    response_model=QueueResponse
)
def get_order_queue(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager", "Order Fulfillment Staff")
    )
):
    return get_queue(db)


# -------------------------------------------------
# UPDATE ORDER PRIORITY
# PATCH /queue/priority
# Admin manually kisi order ki priority badha sakta hai
# -------------------------------------------------
@router.patch(
    "/priority",
    status_code=status.HTTP_200_OK
)
def update_order_priority(
    data: PriorityUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager")
    )
):
    try:
        order = update_priority(
            db=db,
            order_id=data.order_id,
            new_priority=data.new_priority
        )
        return {
            "message": f"Priority updated to {data.new_priority}",
            "order_id": order.order_id,
            "new_priority": order.priority
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
