# ORDER SERVICE
# Business logic:
#   1. create_order()     - idempotency check + order create
#   2. update_status()    - state machine validate + event log
#   3. cancel_order()     - cancel + release reservation
#
# State Machine:
#   pending → confirmed → processing → shipped → delivered
#   (any stage) → cancelled


from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.order_event import OrderEvent
from app.models.product import Product
from app.models.warehouse import Warehouse
from app.models.reservation import Reservation
from app.models.inventory import Inventory



# VALID STATE TRANSITIONS
# Key = current status, Value = allowed next statuses

VALID_TRANSITIONS: dict[str, list[str]] = {
    "pending":    ["confirmed", "cancelled"],
    "confirmed":  ["processing", "cancelled"],
    "processing": ["shipped", "cancelled"],
    "shipped":    ["delivered", "cancelled"],
    "delivered":  [],          # terminal state
    "cancelled":  [],          # terminal state
}



# HELPER: Write event log

def _log_event(
    db: Session,
    order_id: int,
    event_type: str,
    description: str
) -> None:
    event = OrderEvent(
        order_id=order_id,
        event_type=event_type,
        description=description
    )
    db.add(event)


# -------------------------------------------------
# CREATE ORDER
# -------------------------------------------------
def create_order(
    db: Session,
    user_id: int,
    tenant_id: int,
    warehouse_id: int,
    idempotency_key: str,
    items: list[dict],   # [{"product_id": x, "quantity": y}]
    priority: int = 0
) -> Order:
    """
    Create a new order with idempotency protection.
    If same idempotency_key already exists → return existing order.
    """

    # STEP 1: Idempotency check
    # Agar same key pehle se hai to existing order wapas karo
    existing = db.query(Order).filter(
        Order.idempotency_key == idempotency_key
    ).first()

    if existing:
        return existing   # duplicate request — same order return

    # STEP 2: Warehouse exist karta hai?
    # Customer ka tenant_id NULL hota hai — isliye sirf warehouse_id check karo
    # Admin/Staff ke liye tenant bhi match karo
    if tenant_id is None:
        # Customer — koi bhi active warehouse use kar sakta hai
        warehouse = db.query(Warehouse).filter(
            Warehouse.warehouse_id == warehouse_id,
            Warehouse.status == "active"
        ).first()
    else:
        # Admin/Staff — sirf apne tenant ka warehouse
        warehouse = db.query(Warehouse).filter(
            Warehouse.warehouse_id == warehouse_id,
            Warehouse.tenant_id == tenant_id
        ).first()

    if not warehouse:
        raise ValueError("Warehouse not found or not active")

    # STEP 3: Validate products aur unit prices nikalo
    if not items:
        raise ValueError("Order must have at least one item")

    product_ids = [item["product_id"] for item in items]

    # Customer ka tenant_id NULL hota hai
    # Customer kisi bhi tenant ka product order kar sakta hai
    if tenant_id is None:
        products = db.query(Product).filter(
            Product.product_id.in_(product_ids)
        ).all()
    else:
        products = db.query(Product).filter(
            Product.product_id.in_(product_ids),
            Product.tenant_id == tenant_id
        ).all()

    # Sab products mile?
    found_ids = {p.product_id for p in products}
    for pid in product_ids:
        if pid not in found_ids:
            raise ValueError(f"Product {pid} not found in your organization")

    # product_id → unit_price map
    price_map = {p.product_id: p.unit_price for p in products}

    # STEP 4: Order create karo
    new_order = Order(
        user_id=user_id,
        warehouse_id=warehouse_id,
        status="pending",
        priority=priority,
        idempotency_key=idempotency_key,
        updated_at=datetime.now(timezone.utc)
    )
    db.add(new_order)
    db.flush()   # order_id generate karo

  
    for item in items:
        order_item = OrderItem(
            order_id=new_order.order_id,
            product_id=item["product_id"],
            quantity=item["quantity"],
            unit_price=price_map[item["product_id"]]
        )
        db.add(order_item)

  
    _log_event(
        db,
        new_order.order_id,
        "order_placed",
        f"Order placed with {len(items)} item(s), priority={priority}"
    )

    db.commit()
    db.refresh(new_order)

    # Broadcast new order event
    _broadcast_order_event(
        order_id=new_order.order_id,
        status="pending",
        previous_status="none"
    )

    return new_order



def update_order_status(
    db: Session,
    order_id: int,
    new_status: str,
    tenant_id: int
) -> Order:
    """
    Update order status with state machine validation.
    Invalid transitions are rejected.
    On confirmed  → reserve stock automatically.
    On cancelled  → release reservation automatically.
    """

    
    order = (
        db.query(Order)
        .filter(Order.order_id == order_id)
        .with_for_update()
        .first()
    )

    if not order:
        raise ValueError("Order not found")

    current_status = order.status

    allowed = VALID_TRANSITIONS.get(current_status, [])
    if new_status not in allowed:
        raise ValueError(
            f"Cannot move from '{current_status}' to '{new_status}'. "
            f"Allowed transitions: {allowed if allowed else 'none (terminal state)'}"
        )


    order.status     = new_status
    order.updated_at = datetime.now(timezone.utc)

    _log_event(
        db,
        order_id,
        f"status_{new_status}",
        f"Order status changed from '{current_status}' to '{new_status}'"
    )

    if new_status == "confirmed":
        _reserve_stock(db, order)

    if new_status == "cancelled":
        _release_stock(db, order_id)

    db.commit()
    db.refresh(order)

    # WebSocket broadcast — saare connected clients ko notify karo
    _broadcast_order_event(
        order_id=order_id,
        status=new_status,
        previous_status=current_status
    )

    return order



def _reserve_stock(db: Session, order: Order) -> None:
    from app.services.reservation_service import reserve_order_stock
    try:
        reserve_order_stock(
            db=db,
            order_id=order.order_id,
            warehouse_id=order.warehouse_id
        )
    except ValueError as e:
        # Stock reserve nahi ho saka — order confirmed nahi hoga
        raise ValueError(f"Cannot confirm order: {str(e)}")



def _release_stock(db: Session, order_id: int) -> None:
    reservations = db.query(Reservation).filter(
        Reservation.order_id == order_id,
        Reservation.status == "active"
    ).all()

    for reservation in reservations:
        inventory = db.query(Inventory).filter(
            Inventory.inventory_id == reservation.inventory_id
        ).with_for_update().first()

        if inventory:
            inventory.available_quantity += reservation.reserved_quantity
            inventory.reserved_quantity  -= reservation.reserved_quantity
            if inventory.reserved_quantity < 0:
                inventory.reserved_quantity = 0

        reservation.status     = "released"
        reservation.release_at = datetime.now(timezone.utc)


# -------------------------------------------------
# WEBSOCKET BROADCAST HELPER
# Order status change hone pe saare clients ko notify karo
# asyncio.run() use karo kyunki order_service sync hai
# -------------------------------------------------
def _broadcast_order_event(
    order_id: int,
    status: str,
    previous_status: str
) -> None:
    """
    WebSocket ke zariye order event broadcast karo.
    Silently fail hota hai agar koi connection nahi hai.
    """
    import asyncio
    from app.websocket.connection_manager import manager

    event = {
        "type":            "order_update",
        "order_id":        order_id,
        "status":          status,
        "previous_status": previous_status,
        "message":         f"Order #{order_id} status changed to '{status}'"
    }

    # Async broadcast ko sync context se call karo
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # FastAPI async context mein hain — create_task use karo
            asyncio.ensure_future(manager.broadcast(event))
        else:
            loop.run_until_complete(manager.broadcast(event))
    except Exception:
        pass   # broadcast fail hone pe order service affect na ho
