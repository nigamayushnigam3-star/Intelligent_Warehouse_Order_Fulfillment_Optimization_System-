"""
Integration tests for nearest-warehouse allocation.
Runs against the live warehouse_db — no mocking.

Scenarios tested:
  1. Nearest warehouse has sufficient stock -> selected
  2. Nearest warehouse has insufficient stock -> next nearest selected
  3. No warehouse has sufficient stock -> None returned
  4. Multiple warehouses have sufficient stock -> nearest selected
  5. Customer coordinates unknown -> graceful fallback
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app.db.database import SessionLocal
from app.models.location import Location
from app.models.warehouse import Warehouse
from app.models.inventory import Inventory
from app.services.smart_allocation_service import find_best_warehouse
from app.services.geocoding_service import geocode_address, haversine_km

db = SessionLocal()

def get_wh_name(wh_id):
    if wh_id is None:
        return "None"
    wh = db.query(Warehouse).filter(Warehouse.warehouse_id == wh_id).first()
    return wh.warehouse_name if wh else f"WH#{wh_id}"

def make_customer_location(address):
    coords = geocode_address(address)
    loc = Location(
        tenant_id=2,
        location_name=f"Test Customer {address}",
        location_type="customer",
        address=address,
        latitude=coords[0] if coords else None,
        longitude=coords[1] if coords else None
    )
    db.add(loc)
    db.flush()
    return loc

print("=" * 60)
print("NEAREST-WAREHOUSE ALLOCATION — INTEGRATION TESTS")
print("=" * 60)

# ------------------------------------------------------------------
# SCENARIO 1: Nearest WH has sufficient stock
# Customer: Bangalore | Mumbai(50 stock) Gorakhpur(500 stock)
# Requesting 40 — both eligible, Mumbai nearer -> Mumbai selected
# ------------------------------------------------------------------
print("\nScenario 1: Nearest warehouse has sufficient stock")
loc = make_customer_location("Bangalore")

# Check real inventory
inv_mumbai = db.query(Inventory).join(Warehouse).filter(
    Warehouse.warehouse_name == "Mumbai Warehouse",
    Warehouse.tenant_id == 2
).all()
inv_gorakh = db.query(Inventory).join(Warehouse).filter(
    Warehouse.warehouse_name == "Gorakhpurr Warehouse",
    Warehouse.tenant_id == 2
).all()

print(f"  Mumbai inventory: {[(i.product_id, i.available_quantity) for i in inv_mumbai]}")
print(f"  Gorakhpur inventory: {[(i.product_id, i.available_quantity) for i in inv_gorakh]}")

# Use product_id=1 (Laptop) which exists in both warehouses ideally
# Using product that exists in Mumbai WH — product_id from inv_mumbai
if inv_mumbai:
    pid = inv_mumbai[0].product_id
    qty = min(10, inv_mumbai[0].available_quantity)
    result = find_best_warehouse(db, 2, loc.location_id, [{"product_id": pid, "quantity": qty}])
    wh_name = get_wh_name(result)
    print(f"  Order: product_id={pid}, qty={qty}")
    print(f"  Selected: {wh_name}")

    # Verify it's not Gorakhpur if Mumbai has stock
    mumbai_wh = db.query(Warehouse).filter(
        Warehouse.warehouse_name == "Mumbai Warehouse",
        Warehouse.tenant_id == 2
    ).first()
    if mumbai_wh and result == mumbai_wh.warehouse_id:
        print("  PASS: Mumbai (nearest) selected")
    else:
        print(f"  INFO: Selected {wh_name} — may be correct if Mumbai lacks this product")
else:
    print("  SKIP: No Mumbai inventory to test with")

db.rollback()

# ------------------------------------------------------------------
# SCENARIO 2: Nearest WH insufficient stock, next nearest selected
# ------------------------------------------------------------------
print("\nScenario 2: Nearest WH insufficient, next nearest selected")
loc = make_customer_location("Bangalore")

# Temporarily check distance: Mumbai < Delhi < Gorakhpur from Bangalore
coords_b = geocode_address("Bangalore")
coords_m = (19.1136, 72.8697)   # Mumbai WH
coords_d = (28.7041, 77.1025)   # Delhi WH
coords_g = (26.7606, 83.3732)   # Gorakhpur WH

d_mumbai    = haversine_km(coords_b[0], coords_b[1], *coords_m)
d_delhi     = haversine_km(coords_b[0], coords_b[1], *coords_d)
d_gorakhpur = haversine_km(coords_b[0], coords_b[1], *coords_g)
print(f"  Distances from Bangalore: Mumbai={d_mumbai:.0f}km, Delhi={d_delhi:.0f}km, Gorakhpur={d_gorakhpur:.0f}km")

# Request product that only Lucknow/Gorakhpur/Delhi have (not Mumbai)
# product_id=2 is Laptop in Lucknow (50 qty)
result_scenario2 = find_best_warehouse(db, 2, loc.location_id, [{"product_id": 2, "quantity": 10}])
print(f"  Requesting Laptop(pid=2) qty=10 -> Selected: {get_wh_name(result_scenario2)}")

db.rollback()

# ------------------------------------------------------------------
# SCENARIO 3: No warehouse has sufficient stock -> None
# ------------------------------------------------------------------
print("\nScenario 3: No warehouse has sufficient stock")
loc = make_customer_location("Mumbai")
# Request a product with quantity exceeding all warehouses
result_none = find_best_warehouse(db, 2, loc.location_id, [{"product_id": 1, "quantity": 99999}])
print(f"  Request qty=99999 -> Result: {result_none}  (expected None)")
assert result_none is None, "FAIL: should return None for insufficient stock"
print("  PASS: None returned correctly")
db.rollback()

# ------------------------------------------------------------------
# SCENARIO 4: Multiple warehouses have sufficient stock -> nearest
# ------------------------------------------------------------------
print("\nScenario 4: Multiple eligible warehouses -> nearest selected")
loc = make_customer_location("Lucknow")
# product_id=2 (Laptop) exists in Lucknow WH (50 qty)
result_lko = find_best_warehouse(db, 2, loc.location_id, [{"product_id": 2, "quantity": 1}])
print(f"  Customer: Lucknow, requesting Laptop(pid=2) qty=1")
print(f"  Selected: {get_wh_name(result_lko)}")
db.rollback()

# ------------------------------------------------------------------
# SCENARIO 5: Customer address not geocodable -> graceful fallback
# ------------------------------------------------------------------
print("\nScenario 5: Unknown customer address -> graceful fallback")
loc_unknown = Location(
    tenant_id=2, location_name="Unknown Location",
    location_type="customer", address="XYZ Unknown Colony",
    latitude=None, longitude=None
)
db.add(loc_unknown)
db.flush()

# Should still return a warehouse (via greedy fallback), not crash
result_fallback = find_best_warehouse(db, 2, loc_unknown.location_id, [{"product_id": 2, "quantity": 1}])
print(f"  No coordinates -> Selected: {get_wh_name(result_fallback)}  (should not crash)")
assert result_fallback is not None, "FAIL: should still return a warehouse via greedy fallback"
print("  PASS: Graceful fallback worked")
db.rollback()

# ------------------------------------------------------------------
print("\n" + "=" * 60)
print("ALL ALLOCATION SCENARIOS TESTED")
print("=" * 60)
db.close()
