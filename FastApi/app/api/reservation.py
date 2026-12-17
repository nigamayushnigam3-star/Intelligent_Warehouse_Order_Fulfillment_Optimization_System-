# =============================================
# RESERVATION API
# =============================================
# Endpoints:
#   POST  /reservations/reserve              → Atomically reserve stock for an order
#   POST  /reservations/release/{order_id}   → Release reservation (undo stock lock)
#   GET   /reservations/{order_id}           → Check reservation status of an order
#
# Auth: JWT required on all endpoints
# =============================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.db.database import get_db
from app.models.reservation import Reservation
from app.models.inventory import Inventory
from app.models.order import Order
from app.models.user import User
from app.schemas.reservation import (
    ReservationRequest,
    ReservationResponse,
    ReservationStatusResponse
)
from app.services.reservation_service import reserve_order_stock
from app.api.dependencies import get_current_user, require_roles

router = APIRouter(
    prefix="/reservations",
    tags=["Reservations"]
) 


# -------------------------------------------------
# RESERVE STOCK
# POST /reservations/reserve
# Atomically lock stock for an order using
# SELECT FOR UPDATE row locking.
# Auth: Admin / Warehouse Manager
# -------------------------------------------------
@router.post(
    "/reserve",
    status_code=status.HTTP_201_CREATED
)
def reserve_stock(
    request: ReservationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager")
    )
):
    try:
        result = reserve_order_stock(
            db=db,
            order_id=request.order_id,
            warehouse_id=request.warehouse_id
        )
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Stock reservation failed. Please try again."
        )


# -------------------------------------------------
# RELEASE RESERVATION
# POST /reservations/release/{order_id}
# Jab order cancel ho ya reservation expire ho —
# stock wapas inventory mein daal do.
#
# Steps:
#   1. Order ke saare active reservations dhundho
#   2. Har reservation ke liye:
#      - available_quantity badhao
#      - reserved_quantity ghatao
#      - reservation status = 'released'
#   3. Sab kuch ek atomic commit mein
#
# Auth: Admin / Warehouse Manager
# -------------------------------------------------
@router.post(
    "/release/{order_id}",
    status_code=status.HTTP_200_OK
)
def release_reservation(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager")
    )
):
    # Order exist karta hai?
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).with_for_update().first()

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    # Active reservations dhundho
    reservations = db.query(Reservation).filter(
        Reservation.order_id == order_id,
        Reservation.status == "active"
    ).all()

    if not reservations:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active reservations found for this order"
        )

    try:
        released_count = 0

        for reservation in reservations:
            # Inventory row lock karo
            inventory = db.query(Inventory).filter(
                Inventory.inventory_id == reservation.inventory_id
            ).with_for_update().first()

            if inventory:
                # Stock wapas karo
                inventory.available_quantity += reservation.reserved_quantity
                inventory.reserved_quantity  -= reservation.reserved_quantity

                # Reserved quantity kabhi negative nahi honi chahiye
                if inventory.reserved_quantity < 0:
                    inventory.reserved_quantity = 0

            # Reservation status update karo
            reservation.status       = "released"
            reservation.release_at   = datetime.now(timezone.utc)
            released_count += 1

        db.commit()

        return {
            "message":          "Reservation released successfully",
            "order_id":         order_id,
            "released_count":   released_count
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to release reservation"
        )


# -------------------------------------------------
# GET RESERVATION STATUS
# GET /reservations/{order_id}
# Ek order ki saari reservations aur unka status
# Auth: Admin / Warehouse Manager
# -------------------------------------------------
@router.get(
    "/{order_id}",
    response_model=ReservationStatusResponse
)
def get_reservation_status(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager")
    )
):
    # Order exist karta hai?
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    # Saari reservations lao
    reservations = db.query(Reservation).filter(
        Reservation.order_id == order_id
    ).all()

    # Overall status decide karo
    if not reservations:
        overall_status = "no_reservation"
    elif all(r.status == "active" for r in reservations):
        overall_status = "active"
    elif all(r.status == "released" for r in reservations):
        overall_status = "released"
    else:
        overall_status = "partial"

    return ReservationStatusResponse(
        order_id=order_id,
        warehouse_id=order.warehouse_id or 0,
        status=overall_status,
        total_reservations=len(reservations),
        items=[
            ReservationResponse(
                reservation_id=r.reservation_id,
                order_id=r.order_id,
                inventory_id=r.inventory_id,
                warehouse_id=r.warehouse_id,
                reserved_quantity=r.reserved_quantity,
                status=r.status,
                created_at=r.created_at
            )
            for r in reservations
        ]
    )
