
from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext
from jose import jwt

from app.config import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES
)


# 1. Password Hashing Configuration

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


# 2. Hash Password

def hash_password(password: str):

    return pwd_context.hash(password)


# 3. Verify Password

def verify_password(
    plain_password: str,
    hashed_password: str
):

    return pwd_context.verify(
        plain_password,
        hashed_password
    )


# 4. Create JWT Access Token

def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({
        "exp": expire
    })

    encoded_jwt = jwt.encode(
        to_encode,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return encoded_jwt
