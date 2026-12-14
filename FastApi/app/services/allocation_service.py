# =============================================
# ALLOCATION SERVICE
# =============================================
# Greedy Warehouse Allocation Algorithm
#
# Strategy 1 — Greedy Single:
#   Woh warehouse dhundho jisme MAXIMUM
#   required products available hain.
#   Agar koi ek warehouse poora order
#   fulfill kar sake → use karo.
#
# Strategy 2 — Fallback Split:
#   Koi ek warehouse poora fulfill nahi kar sakta.
#   Har product ke liye best warehouse choose karo
#   alag alag (split allocation).
#
# Result:
#   Fully allocated   → sab products kisi warehouse se mile
#   Partially allocated → kuch products nahi mile (stock hi nahi)
# =============================================

from collections import defaultdict
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.inventory import Inventory
from app.models.warehouse import Warehouse
from app.models.product import Product
from app.schemas.allocation import AllocationResponse, ProductAllocationDetail


def allocate_order(
    db: Session,
    order_id: int,
    tenant_id: int
) -> AllocationResponse:
    """
    Main entry point.
    1. Try greedy single warehouse first.
    2. If fails → fallback split across multiple warehouses.
    """

    # ----- STEP 1: Order validate karo -----
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:
        raise ValueError("Order not found")

    if order.status not in ("pending", "confirmed"):
        raise ValueError(
            f"Order is '{order.status}' — allocation only works on pending/confirmed orders"
        )

    # ----- STEP 2: Order items fetch karo -----
    order_items = db.query(OrderItem).filter(
        OrderItem.order_id == order_id
    ).all()

    if not order_items:
        raise ValueError("Order has no items")

    # product_id → required quantity
    required: dict[int, int] = defaultdict(int)
    for item in order_items:
        required[item.product_id] += item.quantity

    product_ids = list(required.keys())

    # ----- STEP 3: Product info fetch karo -----
    products = db.query(Product).filter(
        Product.product_id.in_(product_ids),
        Product.tenant_id == tenant_id
    ).all()
    product_map = {p.product_id: p for p in products}

    # ----- STEP 4: All warehouses fetch karo (tenant-scoped) -----
    warehouses = db.query(Warehouse).filter(
        Warehouse.tenant_id == tenant_id,
        Warehouse.status == "active"
    ).all()

    if not warehouses:
        raise ValueError("No active warehouses found in your organization")

    warehouse_ids  = [w.warehouse_id for w in warehouses]
    warehouse_map  = {w.warehouse_id: w for w in warehouses}

    # ----- STEP 5: Inventory data fetch karo -----
    # warehouse_id → product_id → available_quantity
    inventory_rows = db.query(Inventory).filter(
        Inventory.warehouse_id.in_(warehouse_ids),
        Inventory.product_id.in_(product_ids)
    ).all()

    # Build nested map: wh_id → prod_id → qty
    stock: dict[int, dict[int, int]] = defaultdict(dict)
    for row in inventory_rows:
        stock[row.warehouse_id][row.product_id] = row.available_quantity

    # =============================================
    # STRATEGY 1: GREEDY SINGLE WAREHOUSE
    # =============================================
    best_warehouse_id = _find_best_single_warehouse(
        warehouse_ids, product_ids, required, stock
    )

    if best_warehouse_id is not None:
        # Ek warehouse se poora order fulfill ho sakta hai
        allocations = []
        for pid in product_ids:
            allocations.append(ProductAllocationDetail(
                product_id=pid,
                product_name=product_map[pid].product_name if pid in product_map else f"Product {pid}",
                required_quantity=required[pid],
                allocated_quantity=required[pid],
                warehouse_id=best_warehouse_id,
                warehouse_name=warehouse_map[best_warehouse_id].warehouse_name,
                fulfilled=True
            ))

        return AllocationResponse(
            order_id=order_id,
            strategy_used="greedy_single",
            fully_allocated=True,
            warehouses_used=1,
            allocations=allocations,
            unallocated_products=[],
            message=(
                f"Order fully allocated to warehouse "
                f"'{warehouse_map[best_warehouse_id].warehouse_name}' using greedy strategy."
            )
        )

    # =============================================
    # STRATEGY 2: FALLBACK SPLIT
    # =============================================
    return _fallback_split(
        order_id, product_ids, required,
        stock, warehouse_map, product_map
    )


# -------------------------------------------------
# HELPER: Find best single warehouse
# Returns warehouse_id if found, else None
# -------------------------------------------------
def _find_best_single_warehouse(
    warehouse_ids: list[int],
    product_ids:   list[int],
    required:      dict[int, int],
    stock:         dict[int, dict[int, int]]
) -> int | None:
    """
    Greedy: Score each warehouse by how many products
    it can fully fulfill. Choose the one with highest score.
    If score == total products needed → it can fulfill all.
    """
    best_wh_id    = None
    best_score    = -1

    for wh_id in warehouse_ids:
        wh_stock = stock.get(wh_id, {})
        score = 0

        for pid in product_ids:
            available = wh_stock.get(pid, 0)
            if available >= required[pid]:
                score += 1

        # Can this warehouse fulfill ALL products?
        if score == len(product_ids):
            if score > best_score:
                best_score    = score
                best_wh_id    = wh_id

    return best_wh_id


# -------------------------------------------------
# HELPER: Fallback split across warehouses
# -------------------------------------------------
def _fallback_split(
    order_id:      int,
    product_ids:   list[int],
    required:      dict[int, int],
    stock:         dict[int, dict[int, int]],
    warehouse_map: dict[int, Warehouse],
    product_map:   dict[int, Product]
) -> AllocationResponse:
    """
    For each product find the warehouse with
    maximum available stock (greedy per product).
    """
    allocations        = []
    unallocated        = []
    warehouses_used    = set()

    for pid in product_ids:
        needed    = required[pid]
        best_wh   = None
        best_qty  = 0

        # Warehouse dhundho jisme is product ka max stock hai
        for wh_id, wh_stock in stock.items():
            available = wh_stock.get(pid, 0)
            if available > best_qty:
                best_qty = available
                best_wh  = wh_id

        if best_wh is None or best_qty == 0:
            # Yeh product kisi bhi warehouse mein nahi hai
            unallocated.append(pid)
            allocations.append(ProductAllocationDetail(
                product_id=pid,
                product_name=product_map[pid].product_name if pid in product_map else f"Product {pid}",
                required_quantity=needed,
                allocated_quantity=0,
                warehouse_id=0,
                warehouse_name="Not available",
                fulfilled=False
            ))
        else:
            allocated_qty = min(needed, best_qty)
            fulfilled     = allocated_qty >= needed
            warehouses_used.add(best_wh)

            allocations.append(ProductAllocationDetail(
                product_id=pid,
                product_name=product_map[pid].product_name if pid in product_map else f"Product {pid}",
                required_quantity=needed,
                allocated_quantity=allocated_qty,
                warehouse_id=best_wh,
                warehouse_name=warehouse_map[best_wh].warehouse_name,
                fulfilled=fulfilled
            ))

            if not fulfilled:
                unallocated.append(pid)

    fully_allocated = len(unallocated) == 0

    if fully_allocated:
        msg = (
            f"Order fully allocated across {len(warehouses_used)} "
            f"warehouse(s) using fallback split strategy."
        )
    else:
        msg = (
            f"Order partially allocated. "
            f"{len(unallocated)} product(s) could not be fulfilled due to insufficient stock."
        )

    return AllocationResponse(
        order_id=order_id,
        strategy_used="fallback_split",
        fully_allocated=fully_allocated,
        warehouses_used=len(warehouses_used),
        allocations=allocations,
        unallocated_products=unallocated,
        message=msg
    )
