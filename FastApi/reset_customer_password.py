"""
Customer ka password reset karo.
Run: python reset_customer_password.py
"""
from app.db.database import SessionLocal
from app.models.user import User
from app.core.security import hash_password

db = SessionLocal()

email    = "CustomerX@gmail.com"
new_pwd  = "Customer@123"

user = db.query(User).filter(User.email == email).first()
if user:
    user.password_hash = hash_password(new_pwd)
    db.commit()
    print(f"Password reset successfully!")
    print(f"Email:    {email}")
    print(f"Password: {new_pwd}")
else:
    print("User not found")

db.close()
