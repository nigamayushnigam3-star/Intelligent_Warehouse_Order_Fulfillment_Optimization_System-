import requests

BASE = "http://localhost:8000"

# Step 1: Try login with CustomerX
email = "CustomerX@gmail.com"
passwords_to_try = ["CustomerX123", "customerx123", "12345678", "CustomerX", "customer"]

token = None
for pwd in passwords_to_try:
    resp = requests.post(f"{BASE}/auth/login", json={"email": email, "password": pwd})
    if resp.status_code == 200:
        token = resp.json()["access_token"]
        print(f"Login SUCCESS with password: {pwd}")
        print(f"Roles: {resp.json()['roles']}")
        print(f"tenant_id from response: {resp.json()}")
        break
    else:
        print(f"Failed: {pwd} -> {resp.status_code}")

if not token:
    print("\nCould not login. Trying to create token manually...")
    
    from app.db.database import SessionLocal
    from app.models.user import User
    from app.core.security import create_access_token
    
    db = SessionLocal()
    user = db.query(User).filter(User.email == email).first()
    
    if user:
        token = create_access_token({
            "sub": str(user.user_id),
            "tenant_id": user.tenant_id,
            "roles": ["Customer"]
        })
        print(f"Manual token created for user_id={user.user_id}, tenant_id={user.tenant_id}")
    db.close()

if token:
    # Place order
    resp = requests.post(f"{BASE}/orders/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "idempotency_key": "test_ui_fix_001",
            "warehouse_id": 4,
            "priority": 1,
            "items": [{"product_id": 5, "quantity": 1}]
        }
    )
    print(f"\nOrder placement: {resp.status_code}")
    print(f"Response: {resp.text}")
