
from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash
from config.config import settings
from uuid import uuid4
ALGORITHM = "HS256"

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)

def check_confirm_password(confirm_pass: str, hashed_password: str)-> bool:
    return password_hash.hash(confirm_pass)


def _create_token(user_id: int, token_type: str, lifetime: timedelta) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user_id),
        "type": token_type,
        "jti": str(uuid4()),  # unique ID, useful for revoking
        "iat": now,
        "exp": now + lifetime,
    }
    return jwt.encode(
        claims, settings.SECRET_KEY.get_secret_value(), algorithm=ALGORITHM
    )


def create_access_token(user_id: int) -> str:
    return _create_token(
        user_id, "access", timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )


def create_refresh_token(user_id: int) -> str:
    return _create_token(
        user_id, "refresh", timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )


def decode_token(token: str, expected_type: str) -> dict:
    claims = jwt.decode(
        token,
        settings.SECRET_KEY.get_secret_value(),
        algorithms=[ALGORITHM],
        options={"require": ["sub", "type", "exp"]},
    )
    if claims["type"] != expected_type:
        raise jwt.InvalidTokenError("Wrong token type")
    return claims