from datetime import datetime, timedelta, timezone
import jwt
import bcrypt
from jwt.exceptions import InvalidTokenError
from app.core.config import settings


# -----------------------------------------------
# PASSWORD HASHING — bcrypt (fast + secure)
# cost factor 10 = ~100ms per hash (acceptable)
# Argon2 was 1-3 seconds which made login slow
# -----------------------------------------------

def hash_password(password: str) -> str:
    # Password ko bytes mein convert karo
    pwd_bytes = password.encode("utf-8")
    # Salt generate karo aur hash karo (cost=10)
    salt = bcrypt.gensalt(rounds=10)
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Plain password aur stored hash compare karo
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except Exception:
        return False


# -----------------------------------------------
# JWT TOKEN GENERATION
# -----------------------------------------------
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc)
    })
    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


# -----------------------------------------------
# JWT TOKEN VERIFICATION
# -----------------------------------------------
def decode_access_token(token: str):
    try:
        if not token:
            return None
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"require": ["exp", "sub"]}
        )
        return payload
    except InvalidTokenError as error:
        print("JWT Error:", str(error))
        return None 
