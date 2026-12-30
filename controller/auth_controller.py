

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from config.config import settings
from config.security import create_access_token, create_refresh_token, decode_token,jwt
from model.users import User
from config.session import get_db
from schema.auth import LoginRequest, TokenResponse,RefreshRequest
from schema.users import UserCreate, UserPublic
from services.auth_service import authenticate_user, register_user
from config.exception.errors import EmailAlreadyRegistered

router = APIRouter()


def build_tokens(user_id: int) -> TokenResponse:
    return TokenResponse(
        access_token=create_access_token(user_id),
        refresh_token=create_refresh_token(user_id),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )

@router.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Session = Depends(get_db)):
    try:
        return register_user(db, data)
    except EmailAlreadyRegistered:
        raise HTTPException(status_code=409, detail="Email is already registered")


@router.post("/token", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, str(data.email), data.password)
    if user is None:
        # Same response for unknown email and wrong password.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )

@router.post("/refresh", response_model=TokenResponse)
def refresh(data: RefreshRequest, db: Session = Depends(get_db)):
    invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        claims = decode_token(data.refresh_token, "refresh")
        user_id = int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError):
        raise invalid

    if db.get(User, user_id) is None:  # account was deleted
        raise invalid
    return build_tokens(user_id)