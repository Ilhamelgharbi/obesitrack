# app/auth/jwt_service.py

from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.auth.models import RevokedToken
from app.auth.schemas import TokenData, RoleEnum
from app.config import settings

# ----------------------------
# JWT creation helpers
# ----------------------------
def create_access_token(
    data: dict,
    expires_delta: Optional[int] = None
) -> str:
    """
    Create an **access token** (short-lived JWT).
    - Payload: user data + expiration timestamp.
    - Expiration:
        - Use `expires_delta` (seconds) if provided.
        - Otherwise, fallback to `settings.ACCESS_TOKEN_EXPIRE_SECONDS`.
    - Returns:
        Encoded JWT string.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        seconds=expires_delta or settings.ACCESS_TOKEN_EXPIRE_SECONDS
    )
    to_encode.update({"exp": expire})
    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


def create_refresh_token(data: dict) -> str:
    """
    Create a **refresh token** (longer-lived JWT).
    - Used to get a new access token without logging in again.
    - Expiration is always taken from `settings.REFRESH_TOKEN_EXPIRE_SECONDS`.
    - Returns:
        Encoded JWT string.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        seconds=settings.REFRESH_TOKEN_EXPIRE_SECONDS
    )
    to_encode.update({"exp": expire})
    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


# ----------------------------
# JWT decoding
# ----------------------------
def decode_token(token: str) -> TokenData:
    """
    Decode a JWT and return `TokenData`.
    - Extracts `sub` (user_id) and `role` (for admin check).
    - Validates `exp` automatically (PyJWT raises on expired tokens).
    - Raises:
        401 Unauthorized → if token is invalid, expired, or missing fields.
    - Returns:
        TokenData(user_id, is_admin)
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        user_id = payload.get("sub")
        role = payload.get("role")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing subject (sub)"
            )

        return TokenData(
            user_id=user_id,
            is_admin=(role == RoleEnum.admin)
        )

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )


# ----------------------------
# Token revocation (blacklist system)
# ----------------------------
def revoke_token_db(db: Session, token: str):
    """
    Revoke a token by adding it to the DB blacklist (`RevokedToken`).
    - Prevents the token from being reused after logout.
    - Stores the token with its `expires_at` timestamp (from payload).
    - Raises:
        400 Bad Request → if token is invalid or cannot be decoded.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        exp_timestamp = payload.get("exp")
        if not exp_timestamp:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Token missing expiration"
            )

        expires_at = datetime.fromtimestamp(exp_timestamp, tz=timezone.utc)
        db.add(RevokedToken(token=token, expires_at=expires_at))
        db.commit()

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token"
        )


def is_token_revoked(db: Session, token: str) -> bool:
    """
    Check if a token is blacklisted (revoked).
    - Returns True if token exists in `RevokedToken` table.
    - Returns False otherwise (still valid unless expired).
    """
    return (
        db.query(RevokedToken)
        .filter(RevokedToken.token == token)
        .first()
        is not None
    )
