# =============================================
# SEED LOCATIONS + ROUTES for tenant_id = 19
# =============================================
# Warehouses:
#   ID=10  Lucknow Central Warehouse
#   ID=11  Gorakhpur Regional Warehouse
#   ID=12  Kanpur Distribution Center
#   ID=13  Varanasi Logistics Hub
#   ID=14  Prayagraj Smart Warehouse
#
# Network (UP region):
#
#   Lucknow(1) ──85km── Kanpur(3)
#       |                   |
#     295km               200km
#       |                   |
#   Gorakhpur(2)        Prayagraj(5)
#       |                   |
#     200km               120km
#        \               /
#         \─── 310km ───/
#          Varanasi(4)
# =============================================

from app.db.database import SessionLocal
from app.models.location import Location
from app.models.route_edge import RouteEdge

TENANT_ID = 19

def seed():
    db = SessionLocal()
    try:
        # -------------------------------------------
        # LOCATIONS — matching actual warehouses
        # -------------------------------------------
        locations_data = [
            {
                "name":  "Lucknow Central Warehouse",
                "type":  "warehouse",
                "lat":   26.8467,
                "lng":   80.9462
            },
            {
                "name":  "Gorakhpur Regional Warehouse",
                "type":  "warehouse",
                "lat":   26.7606,
                "lng":   83.3732
            },
            {
                "name":  "Kanpur Distribution Center",
                "type":  "warehouse",
                "lat":   26.4499,
                "lng":   80.3319
            },
            {
                "name":  "Varanasi Logistics Hub",
                "type":  "warehouse",
                "lat":   25.3176,
                "lng":   82.9739
            },
            {
                "name":  "Prayagraj Smart Warehouse",
                "type":  "warehouse",
                "lat":   25.4358,
                "lng":   81.8463
            },
            # Customer zones
            {
                "name":  "Customer Zone Lucknow",
                "type":  "customer",
                "lat":   26.8900,
                "lng":   80.9700
            },
            {
                "name":  "Customer Zone Varanasi",
                "type":  "customer",
                "lat":   25.2800,
                "lng":   83.0000
            },
        ]

        inserted = {}

        for loc in locations_data:
            existing = db.query(Location).filter(
                Location.location_name == loc["name"],
                Location.tenant_id == TENANT_ID
            ).first()

            if existing:
                print(f"  ⏭️  Skipped: {loc['name']}")
                inserted[loc["name"]] = existing.location_id
            else:
                new_loc = Location(
                    tenant_id=TENANT_ID,
                    location_name=loc["name"],
                    location_type=loc["type"],
                    latitude=loc["lat"],
                    longitude=loc["lng"],
                    address=loc["name"] + ", Uttar Pradesh, India"
                )
                db.add(new_loc)
                db.flush()
                inserted[loc["name"]] = new_loc.location_id
                print(f"  ✅ Inserted: {loc['name']} (id={new_loc.location_id})")

        db.commit()

        # -------------------------------------------
        # ROUTE EDGES — distances in km
        # -------------------------------------------
        edges_data = [
            # Warehouses connected to each other
            ("Lucknow Central Warehouse",   "Kanpur Distribution Center",   85),
            ("Lucknow Central Warehouse",   "Gorakhpur Regional Warehouse", 295),
            ("Lucknow Central Warehouse",   "Prayagraj Smart Warehouse",    200),
            ("Kanpur Distribution Center",  "Prayagraj Smart Warehouse",    200),
            ("Prayagraj Smart Warehouse",   "Varanasi Logistics Hub",       120),
            ("Gorakhpur Regional Warehouse","Varanasi Logistics Hub",       310),
            # To customer zones
            ("Lucknow Central Warehouse",   "Customer Zone Lucknow",        10),
            ("Varanasi Logistics Hub",      "Customer Zone Varanasi",       15),
            ("Gorakhpur Regional Warehouse","Customer Zone Lucknow",        300),
            # Reverse edges
            ("Kanpur Distribution Center",  "Lucknow Central Warehouse",    85),
            ("Gorakhpur Regional Warehouse","Lucknow Central Warehouse",    295),
            ("Prayagraj Smart Warehouse",   "Lucknow Central Warehouse",    200),
            ("Prayagraj Smart Warehouse",   "Kanpur Distribution Center",   200),
            ("Varanasi Logistics Hub",      "Prayagraj Smart Warehouse",    120),
            ("Varanasi Logistics Hub",      "Gorakhpur Regional Warehouse", 310),
            ("Customer Zone Lucknow",       "Lucknow Central Warehouse",    10),
            ("Customer Zone Varanasi",      "Varanasi Logistics Hub",       15),
        ]

        edge_count = 0
        for src_name, dst_name, dist in edges_data:
            src_id = inserted.get(src_name)
            dst_id = inserted.get(dst_name)

            if not src_id or not dst_id:
                print(f"  ⚠️  Skipping: {src_name} → {dst_name}")
                continue

            existing = db.query(RouteEdge).filter(
                RouteEdge.source_location_id == src_id,
                RouteEdge.destination_location_id == dst_id
            ).first()

            if existing:
                print(f"  ⏭️  Skipped edge: {src_name} → {dst_name}")
            else:
                db.add(RouteEdge(
                    source_location_id=src_id,
                    destination_location_id=dst_id,
                    distance=dist,
                    is_blocked=False
                ))
                print(f"  ✅ Edge: {src_name} → {dst_name} ({dist}km)")
                edge_count += 1

        db.commit()
        print(f"\n✅ Done! {len(inserted)} locations, {edge_count} edges seeded for tenant_id=19")

    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        import traceback; traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    print(f"Seeding locations for tenant_id={TENANT_ID}...\n")
    seed()
