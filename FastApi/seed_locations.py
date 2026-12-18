# =============================================
# SEED LOCATIONS + ROUTE EDGES
# =============================================
# Yeh script sample locations aur routes
# insert karta hai DB mein taaki Dijkstra
# algorithm test ho sake.
#
# Run kaise karo:
#   cd FastApi
#   python seed_locations.py
#
# Network structure:
#
#   Delhi WH ──50── Noida Hub ──30── Customer Zone A
#       │                │
#      20               60
#       │                │
#   Gurgaon Hub ──40── Customer Zone B
#       │
#      35
#       │
#   Customer Zone C 
# =============================================

from app.db.database import SessionLocal
from app.models.location import Location
from app.models.route_edge import RouteEdge
from app.models.tenant import Tenant

def seed():
    db = SessionLocal()
    try:
        # Pehle ek tenant dhundho
        tenant = db.query(Tenant).first()
        if not tenant:
            print("No tenant found. Please register an Admin first.")
            return

        tenant_id = tenant.tenant_id
        print(f"Using tenant_id: {tenant_id}")

        # -----------------------------------------------
        # LOCATIONS
        # -----------------------------------------------
        locations_data = [
            {"name": "Delhi Warehouse",   "type": "warehouse",      "lat": 28.7041,  "lng": 77.1025},
            {"name": "Noida Hub",         "type": "hub",            "lat": 28.5355,  "lng": 77.3910},
            {"name": "Gurgaon Hub",       "type": "hub",            "lat": 28.4595,  "lng": 77.0266},
            {"name": "Customer Zone A",   "type": "customer",       "lat": 28.5706,  "lng": 77.3219},
            {"name": "Customer Zone B",   "type": "customer",       "lat": 28.4089,  "lng": 77.0423},
            {"name": "Customer Zone C",   "type": "customer",       "lat": 28.3908,  "lng": 77.0500},
            {"name": "Faridabad Point",   "type": "routing_point",  "lat": 28.4082,  "lng": 77.3178},
        ]

        inserted_locations = {}
        for loc in locations_data:
            # Already exists?
            existing = db.query(Location).filter(
                Location.location_name == loc["name"],
                Location.tenant_id == tenant_id
            ).first()

            if existing:
                print(f"  ⏭️  Skipped location: {loc['name']}")
                inserted_locations[loc["name"]] = existing.location_id
            else:
                new_loc = Location(
                    tenant_id=tenant_id,
                    location_name=loc["name"],
                    location_type=loc["type"],
                    latitude=loc["lat"],
                    longitude=loc["lng"],
                    address=loc["name"] + ", India"
                )
                db.add(new_loc)
                db.flush()
                inserted_locations[loc["name"]] = new_loc.location_id
                print(f"  ✅ Inserted location: {loc['name']} (id={new_loc.location_id})")

        db.commit()

        # -----------------------------------------------
        # ROUTE EDGES (bidirectional — dono directions)
        # -----------------------------------------------
        edges_data = [
            # (source_name, dest_name, distance_km)
            ("Delhi Warehouse",  "Noida Hub",        50),
            ("Delhi Warehouse",  "Gurgaon Hub",      20),
            ("Noida Hub",        "Customer Zone A",  30),
            ("Noida Hub",        "Faridabad Point",  60),
            ("Gurgaon Hub",      "Customer Zone B",  40),
            ("Gurgaon Hub",      "Customer Zone C",  35),
            ("Faridabad Point",  "Customer Zone B",  25),
            ("Noida Hub",        "Delhi Warehouse",  50),   # reverse
            ("Gurgaon Hub",      "Delhi Warehouse",  20),   # reverse
            ("Customer Zone A",  "Noida Hub",        30),   # reverse
            ("Customer Zone B",  "Gurgaon Hub",      40),   # reverse
            ("Customer Zone C",  "Gurgaon Hub",      35),   # reverse
        ]

        for src_name, dst_name, dist in edges_data:
            src_id = inserted_locations.get(src_name)
            dst_id = inserted_locations.get(dst_name)

            if not src_id or not dst_id:
                print(f"  ⚠️  Skipping edge {src_name} → {dst_name}: location not found")
                continue

            existing_edge = db.query(RouteEdge).filter(
                RouteEdge.source_location_id == src_id,
                RouteEdge.destination_location_id == dst_id
            ).first()

            if existing_edge:
                print(f"  ⏭️  Skipped edge: {src_name} → {dst_name}")
            else:
                edge = RouteEdge(
                    source_location_id=src_id,
                    destination_location_id=dst_id,
                    distance=dist,
                    is_blocked=False
                )
                db.add(edge)
                print(f"  ✅ Inserted edge: {src_name} → {dst_name} ({dist}km)")

        db.commit()
        print("\n✅ Seeding complete!")
        print(f"   Locations: {len(inserted_locations)}")
        print(f"   Edges: {len(edges_data)}")

    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("Seeding locations and route edges...\n")
    seed()
