# =============================================
# ROLES SEED SCRIPT
# =============================================
# Yeh script ek baar run karo — roles table mein
# saari required roles insert ho jaayengi.
#
# Run kaise karo:
#   cd FastApi
#   python seed_roles.py
# =============================================

from app.db.database import SessionLocal
from app.models.role import Role

# Yeh saari roles chahiye system ko
ROLES = [
    {"role_name": "Admin",                    "description": "Full system access"},
    {"role_name": "Customer",                 "description": "Place and track orders"},
    {"role_name": "Warehouse Manager",        "description": "Manage warehouses and inventory"},
    {"role_name": "Inventory Staff",          "description": "View and update stock levels"},
    {"role_name": "Order Fulfillment Staff",  "description": "Process and fulfill orders"},
]

def seed_roles():
    db = SessionLocal()
    try:
        inserted = 0
        skipped  = 0

        for role_data in ROLES:
            # Already exist karta hai kya?
            existing = db.query(Role).filter(
                Role.role_name == role_data["role_name"]
            ).first()

            if existing:
                print(f"  ⏭️  Skipped (already exists): {role_data['role_name']}")
                skipped += 1
            else:
                new_role = Role(
                    role_name=role_data["role_name"],
                    description=role_data["description"]
                )
                db.add(new_role)
                print(f"  ✅ Inserted: {role_data['role_name']}")
                inserted += 1

        db.commit()
        print(f"\n Done! {inserted} roles inserted, {skipped} skipped.")

    except Exception as e:
        db.rollback()
        print(f"\n Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("Seeding roles...\n")
    seed_roles()
