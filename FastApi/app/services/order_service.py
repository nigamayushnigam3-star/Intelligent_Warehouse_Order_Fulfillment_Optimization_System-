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
from app.models.location import Location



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
    warehouse_id: int | None,
    idempotency_key: str,
    items: list[dict],
    delivery_location_id: int | None = None,
    customer_address: str | None = None,
    priority: int = 0
) -> Order:
    """
    Create a new order with idempotency protection.
    If customer_address is provided → auto-create a route location.
    If warehouse_id is None → auto-assign using Greedy Allocation.
    """

    # STEP 1: Idempotency check
    existing = db.query(Order).filter(
        Order.idempotency_key == idempotency_key
    ).first()
    if existing:
        return existing

    # STEP 2: Validate products
    if not items:
        raise ValueError("Order must have at least one item")

    product_ids = [item["product_id"] for item in items]

    if tenant_id is None:
        products = db.query(Product).filter(
            Product.product_id.in_(product_ids)
        ).all()
    else:
        products = db.query(Product).filter(
            Product.product_id.in_(product_ids),
            Product.tenant_id == tenant_id
        ).all()

    found_ids = {p.product_id for p in products}
    for pid in product_ids:
        if pid not in found_ids:
            raise ValueError(f"Product {pid} not found")

    price_map = {p.product_id: p.unit_price for p in products}

    # STEP 2b: Auto-create customer location if address provided
    # tenant_id may be None for customers — resolve it after warehouse selection
    if customer_address and not delivery_location_id:
        from app.services.location_service import create_customer_location
        from app.models.user import User as UserModel
        customer_user = db.query(UserModel).filter(
            UserModel.user_id == user_id
        ).first()
        customer_name = customer_user.name if customer_user else f"Customer #{user_id}"

        # For null-tenant customers: find the best warehouse first,
        # then use that warehouse's tenant_id for the location
        location_tenant_id = tenant_id
        if location_tenant_id is None:
            # Pre-run warehouse selection to discover the tenant
            from app.services.smart_allocation_service import find_best_warehouse as _find_wh
            temp_wh_id = _find_wh(
                db=db,
                tenant_id=None,
                delivery_location_id=0,       # 0 = no existing location yet
                items=items,
                customer_address_str=customer_address
            )
            if temp_wh_id is not None:
                temp_wh = db.query(Warehouse).filter(
                    Warehouse.warehouse_id == temp_wh_id
                ).first()
                location_tenant_id = temp_wh.tenant_id if temp_wh else None

        if location_tenant_id is None:
            raise ValueError(
                "No warehouse has sufficient stock for your order. "
                "Please try again later."
            )

        loc = create_customer_location(
            db=db,
            tenant_id=location_tenant_id,
            customer_name=customer_name,
            customer_address=customer_address
        )
        delivery_location_id = loc.location_id
        # Update tenant_id so warehouse search is scoped correctly
        if tenant_id is None:
            tenant_id = location_tenant_id

        # Ensure edges are connected — in-transaction, before final commit
        # (The .isnot(None) fix ensures warehouse locations are found correctly)
        from app.services.location_service import _connect_customer_to_warehouses
        _connect_customer_to_warehouses(db, loc)

    # STEP 3: Auto-allocate warehouse if not provided
    if warehouse_id is None:
        if delivery_location_id is not None:
            from app.services.smart_allocation_service import find_best_warehouse
            warehouse_id = find_best_warehouse(
                db=db,
                tenant_id=tenant_id,
                delivery_location_id=delivery_location_id,
                items=items
            )
        else:
            warehouse_id = _auto_select_warehouse(db, tenant_id, items, product_ids)

        if warehouse_id is None:
            raise ValueError(
                "No warehouse has sufficient stock for your order. "
                "Please try again later."
            )
    else:
        if tenant_id is None:
            warehouse = db.query(Warehouse).filter(
                Warehouse.warehouse_id == warehouse_id,
                Warehouse.status == "active"
            ).first()
        else:
            warehouse = db.query(Warehouse).filter(
                Warehouse.warehouse_id == warehouse_id,
                Warehouse.tenant_id == tenant_id
            ).first()
        if not warehouse:
            raise ValueError("Warehouse not found or not active")
        if warehouse.status != "active":
            raise ValueError("Warehouse is not active")

    # STEP 4: Order create karo
    new_order = Order(
        user_id=user_id,
        warehouse_id=warehouse_id,
        status="pending",
        priority=priority,
        idempotency_key=idempotency_key,
        delivery_location_id=delivery_location_id,
        customer_address=customer_address,
        updated_at=datetime.now(timezone.utc)
    )
    db.add(new_order)
    db.flush()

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
        # Customer address bhi remove karo agar koi aur active order nahi
        from app.services.location_service import remove_customer_location_if_delivered
        remove_customer_location_if_delivered(db, order)

    if new_status == "delivered":
        from app.services.location_service import remove_customer_location_if_delivered
        remove_customer_location_if_delivered(db, order)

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


# -------------------------------------------------
# AUTO SELECT WAREHOUSE — Greedy Algorithm
# Woh warehouse choose karo jisme sab products
# available hain — customer ke liye auto selection
# -------------------------------------------------
def _auto_select_warehouse(
    db: Session,
    tenant_id: int | None,
    items: list[dict],
    product_ids: list[int]
) -> int | None:
    """
    Greedy: woh warehouse find karo jisme
    saare required products ka sufficient stock hai.
    """
    from collections import defaultdict
    from app.models.inventory import Inventory

    # Required quantities
    required: dict[int, int] = defaultdict(int)
    for item in items:
        required[item["product_id"]] += item["quantity"]

    # Active warehouses
    if tenant_id is None:
        warehouses = db.query(Warehouse).filter(
            Warehouse.status == "active"
        ).all()
    else:
        warehouses = db.query(Warehouse).filter(
            Warehouse.tenant_id == tenant_id,
            Warehouse.status == "active"
        ).all()

    if not warehouses:
        return None

    warehouse_ids = [w.warehouse_id for w in warehouses]

    # Inventory data fetch
    inventory_rows = db.query(Inventory).filter(
        Inventory.warehouse_id.in_(warehouse_ids),
        Inventory.product_id.in_(product_ids)
    ).all()

    # Build stock map: wh_id → product_id → qty
    stock: dict[int, dict[int, int]] = defaultdict(dict)
    for row in inventory_rows:
        stock[row.warehouse_id][row.product_id] = row.available_quantity

    # Find best warehouse — one that can fulfill all items
    best_wh_id    = None
    best_score    = -1

    for wh in warehouses:
        wh_stock = stock.get(wh.warehouse_id, {})
        score    = 0

        for pid in product_ids:
            available = wh_stock.get(pid, 0)
            if available >= required[pid]:
                score += 1

        # Can this warehouse fulfill ALL products?
        if score == len(product_ids) and score > best_score:
            best_score = score
            best_wh_id = wh.warehouse_id

    return best_wh_id
