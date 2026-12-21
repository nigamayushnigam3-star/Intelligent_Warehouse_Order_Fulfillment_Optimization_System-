# =============================================
# EXPIRY SERVICE
# =============================================
# Expired reservations check karta hai aur
# automatically release karta hai.
#
# expires_at column already reservations
# table mein hai — sirf check + release karna hai.
#
# Run kaise karo:
#   - Manually: POST /payments/check-expiry
#   - Ya automatically background mein
# =============================================

from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models.reservation import Reservation
from app.models.inventory import Inventory
from app.models.order import Order
from app.schemas.payment import ExpiryCheckResponse


def release_expired_reservations(db: Session) -> ExpiryCheckResponse:
    """
    Saari expired reservations dhundho aur release karo.

    Expired = status='active' AND expires_at <= now
    """

    now = datetime.now(timezone.utc)

    # Expired active reservations dhundho
    expired_reservations = db.query(Reservation).filter(
        Reservation.status == "active",
        Reservation.expires_at != None,
        Reservation.expires_at <= now
    ).all()

    if not expired_reservations:
        return ExpiryCheckResponse(
            checked=0,
            expired=0,
            message="No expired reservations found."
        )

    expired_count = 0

    for reservation in expired_reservations:
        try:
            # Inventory row lock karo
            inventory = db.query(Inventory).filter(
                Inventory.inventory_id == reservation.inventory_id
            ).with_for_update().first()

            if inventory:
                # Stock wapas karo
                inventory.available_quantity += reservation.reserved_quantity
                inventory.reserved_quantity  -= reservation.reserved_quantity

                if inventory.reserved_quantity < 0:
                    inventory.reserved_quantity = 0

            # Reservation expire mark karo
            reservation.status     = "expired"
            reservation.release_at = now
            expired_count += 1

            # Order bhi cancel karo
            order = db.query(Order).filter(
                Order.order_id == reservation.order_id
            ).first()

            if order and order.status == "pending":
                order.status     = "cancelled"
                order.updated_at = now

        except Exception:
            continue   # ek fail hone pe baaki continue karo

    db.commit()

    return ExpiryCheckResponse(
        checked=len(expired_reservations),
        expired=expired_count,
        message=(
            f"{expired_count} reservation(s) expired and released. "
            f"Stock returned to inventory."
        )
    )
