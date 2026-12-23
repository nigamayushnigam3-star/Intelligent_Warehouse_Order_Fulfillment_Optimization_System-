from collections import defaultdict
from sqlalchemy.orm import Session
from app.models.inventory import Inventory
from app.models.reservation import Reservation
from app.models.order import Order
from app.models.order_item import OrderItem

def reserve_order_stock(
    db: Session,
    order_id: int,
    warehouse_id: int
):
    """
    Atomically reserve all products of an order
    from one warehouse using PostgreSQL row locking.
    """

    try:
        # STEP 1: Lock the order row
        order = (
            db.query(Order)
            .filter(Order.order_id == order_id)
            .with_for_update()
            .first()
        )

        if order is None:
            raise ValueError("Order not found")

        if order.status not in ("pending", "confirmed"):
            raise ValueError("Only pending or confirmed orders can reserve stock")

        # STEP 2: Check whether order already has active reservations
        existing_reservation = (
            db.query(Reservation)
            .filter(
                Reservation.order_id == order_id,
                Reservation.status == "active"
            )
            .first()
        )

        if existing_reservation:
            raise ValueError("Order already has an active reservation")

        # STEP 3: Get all products in the order
        order_items = (
            db.query(OrderItem)
            .filter(OrderItem.order_id == order_id)
            .all()
        )

        if not order_items:
            raise ValueError("Order has no items")

        # STEP 4: Combine quantities for duplicate product IDs
        required_quantities = defaultdict(int)

        for item in order_items:
            required_quantities[item.product_id] += item.quantity

        product_ids = sorted(required_quantities.keys())

        # STEP 5: Lock inventory rows in a consistent order
        inventory_rows = (
            db.query(Inventory)
            .filter(
                Inventory.warehouse_id == warehouse_id,
                Inventory.product_id.in_(product_ids)
            )
            .order_by(Inventory.product_id)
            .with_for_update()
            .all()
        )

        # STEP 6: Verify every required product has inventory
        inventory_map = {
            row.product_id: row
            for row in inventory_rows
        }

        for product_id in product_ids:

            inventory = inventory_map.get(product_id)

            if inventory is None:
                raise ValueError(
                    f"Product {product_id} is not available "
                    f"in warehouse {warehouse_id}"
                )

            required_quantity = required_quantities[product_id]

            if inventory.available_quantity < required_quantity:
                raise ValueError(
                    f"Insufficient stock for product {product_id}"
                )

        # STEP 7: Update inventory and create reservations
        for product_id in product_ids:

            inventory = inventory_map[product_id]
            quantity = required_quantities[product_id]
            inventory.available_quantity -= quantity
            inventory.reserved_quantity += quantity
            reservation = Reservation(
                order_id=order_id,
                inventory_id=inventory.inventory_id,
                warehouse_id=warehouse_id,
                reserved_quantity=quantity,
                status="active"
            )

            db.add(reservation)

        # STEP 8: Assign the selected warehouse to the order
        if order.warehouse_id is not None:
            if order.warehouse_id != warehouse_id:
                raise ValueError(
                    "Order is already assigned to another warehouse"
                )

        order.warehouse_id = warehouse_id

        # STEP 9: Commit all changes together
        db.commit()

        return {
            "message": "Stock reserved successfully",
            "order_id": order_id,
            "warehouse_id": warehouse_id,
            "reserved_products": len(product_ids)
        }

    except Exception:
        # If anything fails, undo all database changes
        db.rollback()
        raise