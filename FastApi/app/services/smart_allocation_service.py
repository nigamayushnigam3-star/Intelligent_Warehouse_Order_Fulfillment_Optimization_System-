# -*- coding: utf-8 -*-
# =============================================
# SMART ALLOCATION SERVICE
# =============================================
# Nearest-Warehouse + Sufficient-Stock algorithm
#
# Step 1: Customer delivery location ka lat/lng lo
# Step 2: Sirf eligible warehouses rakho (stock check)
# Step 3: Haversine distance se nearest select karo
#
# Fallback chain:
#   1. Haversine   (lat/lng available)
#   2. Dijkstra    (route graph connected)
#   3. Pure greedy (stock only)
# =============================================

import heapq
import math
from collections import defaultdict
from sqlalchemy.orm import Session

from app.models.warehouse import Warehouse
from app.models.inventory import Inventory
from app.models.location import Location
from app.models.route_edge import RouteEdge
from app.services.geocoding_service import haversine_km, geocode_address


def find_best_warehouse(
    db: Session,
    tenant_id,
    delivery_location_id: int,
    items: list,
    customer_address_str: str = None,
) -> int:
    """
    Returns warehouse_id of the nearest eligible warehouse,
    or None if no warehouse can fulfill the full order.

    delivery_location_id=0 means no DB location yet;
    customer_address_str is used directly for geocoding in that case.
    """

    # Build required quantities
    product_ids = [item["product_id"] for item in items]
    required = defaultdict(int)
    for item in items:
        required[item["product_id"]] += item["quantity"]

    # Fetch active warehouses (tenant-scoped when tenant_id given)
    wh_query = db.query(Warehouse).filter(Warehouse.status == "active")
    if tenant_id is not None:
        wh_query = wh_query.filter(Warehouse.tenant_id == tenant_id)
    warehouses = wh_query.all()

    if not warehouses:
        return None

    warehouse_ids = [w.warehouse_id for w in warehouses]

    # Stock check: keep only warehouses that can fulfill all items fully
    inventory_rows = db.query(Inventory).filter(
        Inventory.warehouse_id.in_(warehouse_ids),
        Inventory.product_id.in_(product_ids)
    ).all()

    stock = defaultdict(dict)
    for row in inventory_rows:
        stock[row.warehouse_id][row.product_id] = row.available_quantity

    eligible = []
    for wh in warehouses:
        wh_stock = stock.get(wh.warehouse_id, {})
        if all(wh_stock.get(pid, 0) >= required[pid] for pid in product_ids):
            eligible.append(wh)

    if not eligible:
        return None

    if len(eligible) == 1:
        return eligible[0].warehouse_id

    # Resolve customer coordinates
    cust_lat = None
    cust_lng = None

    # Try DB location first
    if delivery_location_id and delivery_location_id > 0:
        customer_loc = db.query(Location).filter(
            Location.location_id == delivery_location_id
        ).first()
        if customer_loc and customer_loc.latitude is not None:
            cust_lat = float(customer_loc.latitude)
            cust_lng = float(customer_loc.longitude)

    # Fallback: geocode from address string
    if cust_lat is None and customer_address_str:
        coords = geocode_address(customer_address_str)
        if coords:
            cust_lat, cust_lng = coords

    # Strategy 1: Haversine nearest warehouse
    if cust_lat is not None and cust_lng is not None:
        return _nearest_by_haversine(db, eligible, cust_lat, cust_lng)

    # Strategy 2: Dijkstra on route graph
    if delivery_location_id and delivery_location_id > 0:
        result = _nearest_by_dijkstra(db, eligible, delivery_location_id)
        if result is not None:
            return result

    # Strategy 3: Pure greedy (most stocked)
    return _most_stocked(eligible, stock, product_ids, required)


def _nearest_by_haversine(db, eligible, cust_lat, cust_lng):
    """Select the eligible warehouse nearest to (cust_lat, cust_lng)."""
    wh_names = [wh.warehouse_name for wh in eligible]
    wh_locs = db.query(Location).filter(
        Location.location_name.in_(wh_names),
        Location.location_type == "warehouse"
    ).all()

    name_to_coords = {}
    for loc in wh_locs:
        if (loc.location_name not in name_to_coords
                and loc.latitude is not None
                and loc.longitude is not None):
            name_to_coords[loc.location_name] = (
                float(loc.latitude), float(loc.longitude)
            )

    best_wh_id = None
    best_dist = float('inf')
    no_coord_fallback = None

    for wh in eligible:
        coords = name_to_coords.get(wh.warehouse_name)
        if coords is None:
            if no_coord_fallback is None:
                no_coord_fallback = wh.warehouse_id
            continue
        dist = haversine_km(cust_lat, cust_lng, coords[0], coords[1])
        if dist < best_dist:
            best_dist = dist
            best_wh_id = wh.warehouse_id

    return best_wh_id if best_wh_id is not None else no_coord_fallback


def _nearest_by_dijkstra(db, eligible, source_location_id):
    """Dijkstra fallback: match warehouse to route graph node by name."""
    all_locations = db.query(Location).all()
    edges = db.query(RouteEdge).filter(RouteEdge.is_blocked == False).all()

    graph = defaultdict(list)
    for edge in edges:
        graph[edge.source_location_id].append(
            (float(edge.distance), edge.destination_location_id)
        )

    distances = _dijkstra(graph, source_location_id)

    best_wh_id = None
    best_dist = float('inf')

    for wh in eligible:
        wh_location = next(
            (loc for loc in all_locations
             if loc.location_name == wh.warehouse_name),
            None
        )
        if wh_location:
            dist = distances.get(wh_location.location_id, float('inf'))
            if dist < best_dist:
                best_dist = dist
                best_wh_id = wh.warehouse_id

    return best_wh_id if best_wh_id is not None else None


def _most_stocked(eligible, stock, product_ids, required):
    """Greedy fallback: pick eligible warehouse with highest total stock."""
    best_wh = None
    best_total = -1
    for wh in eligible:
        wh_stock = stock.get(wh.warehouse_id, {})
        total = sum(wh_stock.get(pid, 0) for pid in product_ids)
        if total > best_total:
            best_total = total
            best_wh = wh.warehouse_id
    return best_wh


def _dijkstra(graph, source):
    """Standard Dijkstra from source. Returns {location_id: distance}."""
    distances = defaultdict(lambda: float('inf'))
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
