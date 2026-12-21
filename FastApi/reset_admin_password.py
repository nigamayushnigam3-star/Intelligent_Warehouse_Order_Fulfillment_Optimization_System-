"""Reset admin password for tests."""
from app.db.database import SessionLocal
from app.models.user import User
from app.core.security import hash_password

db = SessionLocal()
user = db.query(User).filter(User.email == "AYUSHNIGAM@gmail.com").first()
if user:
    user.password_hash = hash_password("Admin@12345")
    db.commit()
    print(f"Password reset: AYUSHNIGAM@gmail.com / Admin@12345")
db.close()
