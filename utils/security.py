from datetime import datetime, timedelta, timezone                                                                                                                                                                                                              #SABZ IS HERE

from jose import JWTError, jwt

import hashlib

import os

import base64

from config.settings import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

ITERATIONS = 100_000
SALT_LENGTH = 32
HASH_LENGTH = 32

def hash_password(password: str) -> str:
    salt = os.urandom(SALT_LENGTH)
    
    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, ITERATIONS, HASH_LENGTH)
    
    salt_b64 = base64.b64encode(salt).decode('ascii')
    hash_b64 = base64.b64encode(dk).decode('ascii')
    
    return f"{salt_b64}${ITERATIONS}${hash_b64}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        parts = hashed_password.split('$')
        if len(parts) != 3:
            return False
        
        salt_b64, iterations_str, hash_b64 = parts
        salt = base64.b64decode(salt_b64)
        iterations = int(iterations_str)
        
        dk = hashlib.pbkdf2_hmac('sha256', plain_password.encode('utf-8'), salt, iterations, HASH_LENGTH)
        return base64.b64encode(dk).decode('ascii') == hash_b64
    except Exception:
        return False

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None