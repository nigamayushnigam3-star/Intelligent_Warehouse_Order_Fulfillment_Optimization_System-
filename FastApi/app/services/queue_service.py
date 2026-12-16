# =============================================
# QUEUE SERVICE
# =============================================
# Priority Queue + Priority Aging
#
# Priority Queue:
#   Orders sorted by priority (high = first)
#   Same priority → earlier order first (FIFO)
#
# Priority Aging:
#   Agar order bahut der se wait kar raha hai
#   to uski priority automatically badh jaati hai
#   Taaki koi order forever wait na kare
#
# Aging Rule (simple):
#   Every 10 minutes waiting → +1 priority
#   Max effective priority = 100
# =============================================

from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.order import Order
from app.schemas.queue import QueueItemResponse, QueueResponse

# Aging config
AGING_MINUTES_PER_POINT = 10   # har 10 min pe +1 priority
MAX_PRIORITY             = 100  # maximum priority cap


def _calculate_effective_priority(
    original_priority: int,
    created_at: datetime
) -> tuple[int, int]:
    """
    Returns (effective_priority, waiting_minutes)

    Aging formula:
      waiting_minutes = kitni der se order wait kar raha hai
      aging_bonus     = waiting_minutes // AGING_MINUTES_PER_POINT
      effective       = original + aging_bonus (max 100)
    """
    now = datetime.now(timezone.utc)

    # created_at ko timezone aware banao agar nahi hai
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    # Kitne minutes wait kiya
    waiting_minutes = int((now - created_at).total_seconds() / 60)

    # Aging bonus calculate karo
    aging_bonus = waiting_minutes // AGING_MINUTES_PER_POINT

    # Effective priority
    effective = min(original_priority + aging_bonus, MAX_PRIORITY)

    return effective, waiting_minutes


def get_queue(db: Session) -> QueueResponse:
    """
    Pending aur confirmed orders ko priority queue mein return karo.
    Aging apply karke sort karo.
    """

    # Sirf pending aur confirmed orders queue mein hote hain
    orders = db.query(Order).filter(
        Order.status.in_(["pending", "confirmed"])
    ).all()

    queue_items = []

    for order in orders:
        effective_priority, waiting_minutes = _calculate_effective_priority(
            order.priority,
            order.created_at
        )

        queue_items.append(QueueItemResponse(
            order_id=order.order_id,
            status=order.status,
            priority=order.priority,
            effective_priority=effective_priority,
            waiting_minutes=waiting_minutes,
            created_at=order.created_at
        ))

    # Sort karo: effective_priority high = pehle
    # Same priority = purana order pehle (FIFO)
    queue_items.sort(
        key=lambda x: (-x.effective_priority, x.created_at or datetime.min)
    )

    return QueueResponse(
        total_orders=len(queue_items),
        items=queue_items
    )


def update_priority(
    db: Session,
    order_id: int,
    new_priority: int
) -> Order:
    """
    Admin manually kisi order ki priority badha sakta hai.
    """
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:
        raise ValueError("Order not found")

    if order.status not in ["pending", "confirmed"]:
        raise ValueError("Priority can only be changed for pending/confirmed orders")

    order.priority = new_priority
    db.commit()
    db.refresh(order)
    return order
