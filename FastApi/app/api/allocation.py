# =============================================
# ALLOCATION API ROUTER
# =============================================
# Endpoints:
#   POST /allocation/{order_id}  → Run allocation for an order
#   GET  /allocation/{order_id}  → Get last allocation result
#
# Auth: Admin / Warehouse Manager
# =============================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.schemas.allocation import AllocationRequest, AllocationResponse
from app.services.allocation_service import allocate_order
from app.api.dependencies import require_roles

router = APIRouter(
    prefix="/allocation",
    tags=["Allocation"]
)


# -------------------------------------------------
# RUN ALLOCATION
# POST /allocation/{order_id}
# Greedy algo run karo — best warehouse(s) choose karo 
# Auth: Admin / Warehouse Manager
# -------------------------------------------------
@router.post(
    "/{order_id}",
    response_model=AllocationResponse,
    status_code=status.HTTP_200_OK
)
def run_allocation(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager")
    )
):
    try:
        result = allocate_order(
            db=db,
            order_id=order_id,
            tenant_id=current_user.tenant_id
        )
        return result

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        ) 
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Allocation failed. Please try again."
        )              
