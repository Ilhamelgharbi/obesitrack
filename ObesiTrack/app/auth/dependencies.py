from fastapi import Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from typing import Optional

from app.database.db import get_db
from app.auth.services import get_user_by_id
from app.auth.jwt_service import decode_token, is_token_revoked
from app.auth.models import User, RoleEnum 

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:  
    if is_token_revoked(db, token):
        raise HTTPException(status_code=401, detail="Token revoked. Please log in again.")

    token_data = decode_token(token)
    if not token_data.user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_obj = get_user_by_id(db, token_data.user_id)  # Avoid conflict with "user" variable
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")

    return user_obj


def get_current_user_optional(
    request: Request,
    db: Session = Depends(get_db)
) -> Optional[User]: 
    auth_header = request.headers.get("Authorization")
    token = None
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header[len("Bearer "):]
    elif "access_token" in request.cookies:
        token = request.cookies.get("access_token")

    if not token or is_token_revoked(db, token):
        return None

    try:
        token_data = decode_token(token)
    except Exception:
        return None

    if not token_data.user_id:
        return None

    return get_user_by_id(db, token_data.user_id)


def login_required(request: Request, db: Session = Depends(get_db)) -> User:  
    user_obj = get_current_user_optional(request, db)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_307_TEMPORARY_REDIRECT,
            detail="Not authenticated",
            headers={"Location": "/login"}
        )
    return user_obj


# ----------------------------
# Role-based authorization
# ----------------------------
def user_required(current_user: User = Depends(login_required)) -> User:  
    if current_user.role != RoleEnum.user:
        raise HTTPException(
            status_code=303,
            detail="User access required",
            headers={"Location": "/home?denied=user"}
        )
    return current_user


def admin_required(current_user: User = Depends(login_required)) -> User:  
    if current_user.role != RoleEnum.admin:
        raise HTTPException(
            status_code=303,
            detail="Admin access required",
            headers={"Location": "/home?denied=admin"}
        )
    return current_user
