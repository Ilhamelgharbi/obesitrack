# Author: Ilham
# app/auth/services.py

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.auth.schemas import UserCreate, UserLogin, Token, RoleEnum, StatusEnum
from app.auth.models import User
from app.auth.utils import hash_password, validate_password, verify_password
from app.auth.jwt_service import (
    create_access_token,
    create_refresh_token,
    is_token_revoked,
    revoke_token_db,
    decode_token
)

# ----------------------------
# 1️⃣ Register a new user
# ----------------------------
def register_user(db: Session, user_data: UserCreate) -> Token:
    """Register a new user and return tokens."""
    if user_data.password != user_data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")

    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    validate_password(user_data.password)
    hashed_pw = hash_password(user_data.password)

    user_obj = User(
        nom=user_data.nom,
        email=user_data.email,
        password_hash=hashed_pw,
        role=RoleEnum.user,
        status=StatusEnum.active
    )
    db.add(user_obj)
    db.commit()
    db.refresh(user_obj)

    access_token = create_access_token({"sub": str(user_obj.id), "role": user_obj.role})
    refresh_token = create_refresh_token({"sub": str(user_obj.id), "role": user_obj.role})

    return Token(access_token=access_token, refresh_token=refresh_token, user_role=user_obj.role)

# ----------------------------
# 2️⃣ Authenticate user
# ----------------------------
def authenticate_user(db: Session, login_data: UserLogin) -> Token:
    """Authenticate user with email & password."""
    user_obj = db.query(User).filter(User.email == login_data.email).first()

    if not user_obj:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user_obj.password_hash:
        raise HTTPException(status_code=400, detail="This account uses Google login only.")

    if not verify_password(login_data.password, user_obj.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if user_obj.status != StatusEnum.active:
        raise HTTPException(status_code=403, detail="Account is inactive")

    access_token = create_access_token({"sub": str(user_obj.id), "role": user_obj.role})
    refresh_token = create_refresh_token({"sub": str(user_obj.id), "role": user_obj.role})

    return Token(access_token=access_token, refresh_token=refresh_token, user_role=user_obj.role)

# ----------------------------
# 3️⃣ Logout user
# ----------------------------
def logout_user(db: Session, access_token: str, refresh_token: str):
    """Logout user by revoking tokens."""
    revoke_token_db(db, access_token)
    revoke_token_db(db, refresh_token)
    return {"message": "Successfully logged out"}

# ----------------------------
# 4️⃣ Get user by ID
# ----------------------------
def get_user_by_id(db: Session, user_id: int):
    """Fetch user by ID."""
    return db.query(User).filter(User.id == user_id).first()

# ----------------------------
# 5️⃣ Refresh access token
# ----------------------------
def refresh_user_token(db: Session, refresh_token: str) -> Token:
    """Generate a new access token from a refresh token."""
    if is_token_revoked(db, refresh_token):
        raise HTTPException(status_code=401, detail="Refresh token revoked")

    token_data = decode_token(refresh_token)
    if not token_data.user_id:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user_obj = get_user_by_id(db, token_data.user_id)
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")

    new_access_token = create_access_token({"sub": str(user_obj.id), "role": user_obj.role})
    return Token(access_token=new_access_token, refresh_token=refresh_token, user_role=user_obj.role)

# ----------------------------
# 6️⃣ Login with Google OAuth
# ----------------------------
def login_with_google(db: Session, google_profile: dict, auto_register: bool = False) -> Token:
    """Login with Google OAuth."""
    google_id = google_profile.get("sub")
    email = google_profile.get("email")

    if not email:
        raise HTTPException(status_code=400, detail="Google account has no email")

    user_obj = None

    if hasattr(User, "google_id"):
        user_obj = db.query(User).filter(User.google_id == google_id).first()

    if not user_obj:
        user_obj = db.query(User).filter(User.email == email).first()
        if user_obj and hasattr(user_obj, "google_id") and not user_obj.google_id:
            user_obj.google_id = google_id
            db.commit()
            db.refresh(user_obj)

    if not user_obj:
        if not auto_register:
            raise HTTPException(status_code=404, detail="User not registered. Please sign up first.")

        # Auto-register new user
        user_obj = User(
            nom=google_profile.get("name", "Google User"),
            email=email,
            google_id=google_id,
            role=RoleEnum.user,
            status=StatusEnum.active
        )
        db.add(user_obj)
        db.commit()
        db.refresh(user_obj)

    access_token = create_access_token({"sub": str(user_obj.id), "role": user_obj.role})
    refresh_token = create_refresh_token({"sub": str(user_obj.id), "role": user_obj.role})

    return Token(access_token=access_token, refresh_token=refresh_token, user_role=user_obj.role)
