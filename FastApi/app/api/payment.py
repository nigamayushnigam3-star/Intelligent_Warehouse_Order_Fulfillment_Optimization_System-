# =============================================
# PAYMENT API
# =============================================
# Endpoints:
#   POST /payments/simulate        → Payment simulate karo
#   POST /payments/check-expiry    → Expired reservations release karo
#   GET  /payments/order/{id}      → Order ki payment history
#
# Auth: JWT required
# =============================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta

from app.db.database import get_db
from app.models.payment_attempt import Payment
from app.models.reservation import Reservation
from app.models.user import User
from app.schemas.payment import (
    PaymentSimulateRequest,
    PaymentSimulateResponse,
    PaymentResponse,
    ExpiryCheckResponse
)
from app.services.payment_service import simulate_payment
from app.services.expiry_service import release_expired_reservations
from app.api.dependencies import get_current_user, require_roles

router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)


# -------------------------------------------------
# SIMULATE PAYMENT
# POST /payments/simulate
# "success" → order confirmed + stock reserved
# "failure" → order cancelled + stock released
# Auth: Customer / Admin
# -------------------------------------------------
@router.post(
    "/simulate",
    response_model=PaymentSimulateResponse
)
def simulate(
    data: PaymentSimulateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Customer", "Admin", "Warehouse Manager")
    )
):
    try:
        return simulate_payment(
            db=db,
            order_id=data.order_id,
            result=data.result
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Payment simulation failed."
        )


# -------------------------------------------------
# CHECK EXPIRY
# POST /payments/check-expiry
# Manually expired reservations release karo
# Auth: Admin / Warehouse Manager
# -------------------------------------------------
@router.post(
    "/check-expiry",
    response_model=ExpiryCheckResponse
)
def check_expiry(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager")
    )
):
    return release_expired_reservations(db)


# -------------------------------------------------
# SET RESERVATION EXPIRY
# POST /payments/set-expiry/{order_id}
# Reservation pe expiry time set karo (testing ke liye)
# Auth: Admin
# -------------------------------------------------
@router.post(
    "/set-expiry/{order_id}",
    status_code=status.HTTP_200_OK
)
def set_expiry(
    order_id: int,
    minutes: int = 15,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin"))
):
    """
    Order ki active reservations pe expiry time set karo.
    minutes = kitni der mein expire ho (default 15 min)
    """
    reservations = db.query(Reservation).filter(
        Reservation.order_id == order_id,
        Reservation.status == "active"
    ).all()

    if not reservations:
        raise HTTPException(
            status_code=404,
            detail="No active reservations found for this order"
        )

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=minutes)

    for r in reservations:
        r.expires_at = expires_at

    db.commit()

    return {
        "message": f"Expiry set for {len(reservations)} reservation(s)",
        "order_id": order_id,
        "expires_at": expires_at.isoformat(),
        "minutes": minutes
    }


# -------------------------------------------------
# GET PAYMENT HISTORY
# GET /payments/order/{order_id}
# Order ki saari payment attempts
# -------------------------------------------------
@router.get(
    "/order/{order_id}",
    response_model=list[PaymentResponse]
)
def get_payment_history(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    payments = db.query(Payment).filter(
        Payment.order_id == order_id
    ).all()

    return [
        PaymentResponse(
            payment_id=p.payment_id,
            order_id=p.order_id,
            amount=p.amount,
            status=p.status,
            transaction_reference=p.transaction_reference,
            created_at=p.created_at
        )
        for p in payments
    ]
