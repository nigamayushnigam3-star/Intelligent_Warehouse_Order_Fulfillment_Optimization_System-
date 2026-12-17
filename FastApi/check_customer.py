from app.db.database import SessionLocal
from app.models.user import User
from app.core.security import verify_password

db = SessionLocal()
user = db.query(User).filter(User.email == 'CustomerX@gmail.com').first()

if user:
    print('Hash:', user.password_hash[:15])
    is_argon2 = user.password_hash.startswith('$argon2')
    is_bcrypt = user.password_hash.startswith('$2b')
    print('Argon2:', is_argon2)
    print('Bcrypt:', is_bcrypt)
    
    # Test common passwords
    for pwd in ['customer123', 'Customer123', '12345678', 'password', 'customerx']:
        try:
            result = verify_password(pwd, user.password_hash)
            if result:
                print(f'PASSWORD FOUND: {pwd}')
        except Exception as e:
            print(f'Error with {pwd}: {e}')
else:
    print('User not found')

db.close()
