# =============================================
# PAYMENT SERVICE
# =============================================
# Payment simulate karta hai.
#
# Flow:
#   simulate_payment(order_id, result)
#     ↓
#   "success" → order confirmed + stock reserved
#   "failure" → order cancelled + stock released
# =============================================

import uuid
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models.payment_attempt import Payment
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.services.order_service import update_order_status
from app.schemas.payment import PaymentSimulateResponse, PaymentResponse


def simulate_payment(
    db: Session,
    order_id: int,
    result: str   # "success" or "failure"
) -> PaymentSimulateResponse:
    """
    Payment simulate karo.
    result = "success" → order confirm karo
    result = "failure" → order cancel karo
    """

    # Validate result value
    if result not in ("success", "failure"):
        raise ValueError("result must be 'success' or 'failure'")

    # Order exist karta hai?
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:
        raise ValueError(f"Order {order_id} not found")

    # Order pending ya confirmed hona chahiye
    if order.status not in ("pending", "confirmed"):
        raise ValueError(
            f"Cannot process payment for order with status '{order.status}'"
        )

    # Order ka total amount calculate karo
    items = db.query(OrderItem).filter(
        OrderItem.order_id == order_id
    ).all()

    total_amount = sum(
        float(item.unit_price) * item.quantity
        for item in items
    ) if items else 0.0

    # Payment record banao
    payment_status = "success" if result == "success" else "failed"
    transaction_ref = f"TXN-{uuid.uuid4().hex[:12].upper()}" if result == "success" else None

    payment = Payment(
        order_id=order_id,
        amount=total_amount,
        status=payment_status,
        transaction_reference=transaction_ref
    )
    db.add(payment)
    db.flush()

    # Order status update karo
    if result == "success":
        # confirmed → stock reserve hoga automatically
        new_order_status = "confirmed"
        message = (
            f"Payment successful! ₹{total_amount:.2f} charged. "
            f"Transaction: {transaction_ref}. "
            f"Order #{order_id} confirmed and stock reserved."
        )
    else:
        # cancelled → stock release hoga automatically
        new_order_status = "cancelled"
        message = (
            f"Payment failed. Order #{order_id} has been cancelled. "
            f"Any reserved stock has been released back to inventory."
        )

    # Update order status via state machine
    try:
        # tenant_id — order ke warehouse se nikalo
        from app.models.warehouse import Warehouse
        warehouse = db.query(Warehouse).filter(
            Warehouse.warehouse_id == order.warehouse_id
        ).first()
        tenant_id = warehouse.tenant_id if warehouse else None

        update_order_status(
            db=db,
            order_id=order_id,
            new_status=new_order_status,
            tenant_id=tenant_id
        )
    except ValueError as e:
        db.rollback()
        raise ValueError(f"Could not update order status: {str(e)}")

    db.refresh(payment)

    return PaymentSimulateResponse(
        payment=PaymentResponse(
            payment_id=payment.payment_id,
            order_id=payment.order_id,
            amount=payment.amount,
            status=payment.status,
            transaction_reference=payment.transaction_reference,
            created_at=payment.created_at
        ),
        order_status=new_order_status,
        message=message,
        success=(result == "success")
    )
