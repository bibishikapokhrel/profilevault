import os
import bcrypt
from datetime import datetime, timedelta, timezone
from jose import jwt

SECRET_KEY=os.getenv("JWT_SECRET")
if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET environment variable is not set")
ALGORITHM="HS256"

def hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt()).decode()

def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())

def create_access_token(user_id: str)->str:
    payload={
        "sub": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(days=5),
        "type": "access"

    }
    return jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)

def decode_token(token: str)->str:
    payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
    return payload.get("sub")