# =============================================
# LOCATION SERVICE
# =============================================
# Automatically manages route graph locations:
#
#   1. create_warehouse_location()
#      → Jab admin warehouse banata hai, us warehouse
#        ka ek Location record bhi route graph mein
#        create hota hai (type = 'warehouse').
#
#   2. create_customer_location()
#      → Jab customer order place karta hai apna
#        address deke, ek Location record create
#        hota hai (type = 'customer').
#        Woh location_id order mein save hoti hai.
#
#   3. remove_customer_location_if_delivered()
#      → Jab order 'delivered' ho jata hai, check karo
#        ki us customer ki aur koi active (non-delivered,
#        non-cancelled) order hai ya nahi.
#        Agar nahi → uski location delete kar do.
#
# =============================================

from sqlalchemy.orm import Session
from app.models.location import Location
from app.models.order import Order
from app.models.warehouse import Warehouse
from app.models.route_edge import RouteEdge
from app.services.geocoding_service import geocode_address, haversine_km


def _connect_customer_to_warehouses(db: Session, customer_loc: Location) -> None:
    """
    When a customer location is created, insert route edges connecting it
    to every warehouse location in the same tenant.
    Distance is computed using Haversine from lat/lng.
    If customer has no coordinates, skip — no edges created.
    """
    if customer_loc.latitude is None or customer_loc.longitude is None:
        print(f"[EDGES] Skipping {customer_loc.location_id} — no coordinates")
        return

    # All warehouse locations for the same tenant
    wh_locs = db.query(Location).filter(
        Location.tenant_id    == customer_loc.tenant_id,
        Location.location_type == "warehouse",
        Location.latitude.isnot(None),
        Location.longitude.isnot(None)
    ).all()

    print(f"[EDGES] Customer loc {customer_loc.location_id} (tenant={customer_loc.tenant_id}): found {len(wh_locs)} warehouse locations")

    for wh in wh_locs:
        dist = round(haversine_km(
            float(customer_loc.latitude),  float(customer_loc.longitude),
            float(wh.latitude),            float(wh.longitude)
        ), 1)

        # Insert both directions (bidirectional)
        for src_id, dst_id in [
            (customer_loc.location_id, wh.location_id),
            (wh.location_id, customer_loc.location_id),
        ]:
            existing = db.query(RouteEdge).filter(
                RouteEdge.source_location_id      == src_id,
                RouteEdge.destination_location_id == dst_id
            ).first()
            if not existing:
                db.add(RouteEdge(
                    source_location_id=src_id,
                    destination_location_id=dst_id,
                    distance=dist,
                    is_blocked=False
                ))
                print(f"[EDGES] Added edge {src_id} -> {dst_id} ({dist}km)")


def create_warehouse_location(
    db: Session,
    warehouse: Warehouse
) -> Location:
    """
    Warehouse create hone ke baad uska Location
    route graph mein add karo.
    Already exists? Return existing.
    """
    # Check: same warehouse ke liye location already hai?
    existing = db.query(Location).filter(
        Location.tenant_id    == warehouse.tenant_id,
        Location.location_name == warehouse.warehouse_name,
        Location.location_type == "warehouse"
    ).first()

    if existing:
        return existing

    loc = Location(
        tenant_id     = warehouse.tenant_id,
        location_name = warehouse.warehouse_name,
        location_type = "warehouse",
        address       = warehouse.address or warehouse.warehouse_name,
        latitude      = None,
        longitude     = None
    )
    db.add(loc)
    db.flush()   # location_id generate karo
    return loc


def create_customer_location(
    db: Session,
    tenant_id: int,
    customer_name: str,
    customer_address: str
) -> Location:
    """
    Customer order place karte waqt uska delivery
    address route graph mein add karo.
    Same address already hai? Return existing.
    """
    # Use plain hyphen instead of em dash to avoid encoding issues
    label = customer_name + " - " + customer_address

    existing = db.query(Location).filter(
        Location.tenant_id    == tenant_id,
        Location.address      == customer_address,
        Location.location_type == "customer"
    ).first()

    if existing:
        return existing

    # Try to geocode the address for Haversine distance calculation
    coords = geocode_address(customer_address)
    lat = coords[0] if coords else None
    lng = coords[1] if coords else None

    loc = Location(
        tenant_id     = tenant_id,
        location_name = label,
        location_type = "customer",
        address       = customer_address,
        latitude      = lat,
        longitude     = lng
    )
    db.add(loc)
    db.flush()   # get location_id before inserting edges

    # Connect this customer location to all warehouse locations via Haversine edges
    _connect_customer_to_warehouses(db, loc)

    return loc


def remove_customer_location_if_delivered(
    db: Session,
    order: Order
) -> None:
    """
    Order delivered/cancelled ho gaya — check karo ki is
    customer ki delivery location ab bhi kisi
    active order se linked hai ya nahi.
    Agar nahi → location delete kar do.
    """
    # Re-fetch a fresh copy to ensure delivery_location_id is loaded
    # (the passed order object may be a locked copy without new columns)
    fresh_order = db.query(Order).filter(
        Order.order_id == order.order_id
    ).first()

    loc_id = fresh_order.delivery_location_id if fresh_order else order.delivery_location_id
    if not loc_id:
        return  # Is order mein koi customer location nahi tha

    # Check: koi aur active order hai is location pe?
    # Active = not delivered and not cancelled
    active_order = db.query(Order).filter(
        Order.delivery_location_id == loc_id,
        Order.order_id             != order.order_id,
        Order.status.notin_(["delivered", "cancelled"])
    ).first()

    if active_order:
        # Aur bhi active orders hain — location rakhna hai
        return

    # Koi active order nahi — location delete karo
    loc = db.query(Location).filter(
        Location.location_id   == loc_id,
        Location.location_type == "customer"
    ).first()

    if loc:
        db.delete(loc)
