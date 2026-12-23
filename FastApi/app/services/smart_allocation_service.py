# =============================================
# SMART ALLOCATION SERVICE
# =============================================
# Dijkstra + Greedy combined algorithm:
#
# Step 1: Customer ki delivery location lo
# Step 2: Har warehouse se customer tak distance
#         calculate karo (Dijkstra)
# Step 3: Jo warehouse mein sab products available
#         hain (Greedy) + nearest hai (Dijkstra)
#         → woh warehouse select karo
#
# Example:
#   Customer: Lucknow Zone (location_id=13)
#   Warehouse A (Lucknow) → 10km, stock: ✅
#   Warehouse B (Kanpur)  → 95km, stock: ✅
#   Warehouse C (Varanasi)→ 330km, stock: ✅
#   → Select Warehouse A (nearest + stocked)
# =============================================

import heapq
from collections import defaultdict
from sqlalchemy.orm import Session

from app.models.warehouse import Warehouse
from app.models.inventory import Inventory
from app.models.location import Location
from app.models.route_edge import RouteEdge


def find_best_warehouse(
    db: Session,
    tenant_id: int | None,
    delivery_location_id: int,
    items: list[dict],   # [{"product_id": x, "quantity": y}]
) -> int | None:
    """
    Best warehouse find karo:
    - Stock available hona chahiye (Greedy)
    - Customer se nearest hona chahiye (Dijkstra)

    Returns: warehouse_id ya None
    """

    product_ids = [item["product_id"] for item in items]
    required: dict[int, int] = defaultdict(int)
    for item in items:
        required[item["product_id"]] += item["quantity"]

    # ----- Step 1: Active warehouses fetch karo -----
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

    # ----- Step 2: Stock check karo (Greedy) -----
    inventory_rows = db.query(Inventory).filter(
        Inventory.warehouse_id.in_(warehouse_ids),
        Inventory.product_id.in_(product_ids)
    ).all()

    stock: dict[int, dict[int, int]] = defaultdict(dict)
    for row in inventory_rows:
        stock[row.warehouse_id][row.product_id] = row.available_quantity

    # Sirf woh warehouses jo sab products fulfill kar saken
    stocked_warehouses = []
    for wh in warehouses:
        wh_stock = stock.get(wh.warehouse_id, {})
        can_fulfill = all(
            wh_stock.get(pid, 0) >= required[pid]
            for pid in product_ids
        )
        if can_fulfill:
            stocked_warehouses.append(wh)

    if not stocked_warehouses:
        # Koi ek warehouse poora fulfill nahi kar sakta
        # Fallback: greedy single (stock only, no distance)
        return _greedy_fallback(stock, warehouses, product_ids, required)

    if len(stocked_warehouses) == 1:
        return stocked_warehouses[0].warehouse_id

    # ----- Step 3: Dijkstra — har stocked warehouse ki distance -----
    # Location graph build karo
    all_locations = db.query(Location).all()
    location_map = {loc.location_id: loc for loc in all_locations}

    edges = db.query(RouteEdge).filter(
        RouteEdge.is_blocked == False
    ).all()

    graph: dict[int, list[tuple[float, int]]] = defaultdict(list)
    for edge in edges:
        graph[edge.source_location_id].append(
            (float(edge.distance), edge.destination_location_id)
        )

    # Dijkstra from delivery_location_id
    distances = _dijkstra(graph, delivery_location_id)

    # ----- Step 4: Warehouse ka location_id match karo -----
    # Warehouse name se location match karo
    best_wh_id   = None
    best_distance = float('inf')

    for wh in stocked_warehouses:
        # Warehouse ka location dhundho (name match)
        wh_location = next(
            (loc for loc in all_locations
             if loc.location_name == wh.warehouse_name),
            None
        )

        if wh_location:
            dist = distances.get(wh_location.location_id, float('inf'))
        else:
            # Location nahi mila — distance = infinity (last preference)
            dist = float('inf')

        if dist < best_distance:
            best_distance = dist
            best_wh_id    = wh.warehouse_id

    # Agar koi bhi warehouse location se match nahi hua
    # to pehla stocked warehouse return karo
    if best_wh_id is None:
        best_wh_id = stocked_warehouses[0].warehouse_id

    return best_wh_id


def _dijkstra(
    graph: dict[int, list[tuple[float, int]]],
    source: int
) -> dict[int, float]:
    """
    Dijkstra algorithm — source se saari locations ki distance.
    Returns: {location_id: distance}
    """
    distances: dict[int, float] = defaultdict(lambda: float('inf'))
    distances[source] = 0.0
    heap = [(0.0, source)]
    visited = set()

    while heap:
        dist, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)

        for edge_dist, neighbor in graph.get(node, []):
            new_dist = dist + edge_dist
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                heapq.heappush(heap, (new_dist, neighbor))

    return dict(distances)


def _greedy_fallback(
    stock: dict[int, dict[int, int]],
    warehouses: list,
    product_ids: list[int],
    required: dict[int, int]
) -> int | None:
    """
    Fallback: sirf stock dekho, distance ignore karo.
    Jo warehouse highest score (most products) fulfill kare.
    """
    best_wh   = None
    best_score = -1

    for wh in warehouses:
        wh_stock = stock.get(wh.warehouse_id, {})
        score = sum(
            1 for pid in product_ids
            if wh_stock.get(pid, 0) >= required[pid]
        )
        if score > best_score:
            best_score = score
            best_wh    = wh.warehouse_id

    return best_wh
