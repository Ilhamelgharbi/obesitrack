# app/user_management/services.py
# Author: Ilham
# Updated version with ordering, filtering, and safe commits
# Adapted to generic User model

from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.auth.models import User
from app.auth.services import get_user_by_id
from app.auth.utils import hash_password, validate_password
from typing import Optional, List

# ================================================================
# 🔹 Get all users (newest first)
# ================================================================
def get_all_users(db: Session, newest_first: bool = True) -> List[User]:
    """
    Retrieve all users from the database.

    Args:
        db (Session): SQLAlchemy session
        newest_first (bool): if True, order from newest to oldest
    Returns:
        list[User]: list of all users
    """
    query = db.query(User)
    if newest_first:
        query = query.order_by(User.id.desc())
    return query.all()


# ================================================================
# 🔹 Toggle status (active <-> suspended)
# ================================================================
def _toggle_status_inplace(user: User):
    """Toggle user status in memory without committing."""
    user.status = "suspended" if user.status == "active" else "active"


# ================================================================
# 🔹 Toggle role (user <-> admin)
# ================================================================
def _toggle_role_inplace(user: User):
    """Toggle user role in memory without committing."""
    user.role = "admin" if user.role == "user" else "user"


# ================================================================
# 🔹 Update user profile (name/email/password/role/status)
# ================================================================
def update_user_profile(
    db: Session,
    user_id: int,
    nom: str,
    email: str,
    password: Optional[str] = None,
    role: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = None
) -> User:
    """
    Update a user's profile according to rules:
    - Users can update their own name/email/password
    - Admins can update role/status of other users
    """
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check duplicate email
    if db.query(User).filter(User.email == email, User.id != user_id).first():
        raise HTTPException(status_code=400, detail="Email already in use")

    # Update name & email
    user.nom = nom
    user.email = email

    # Update password if user is modifying own profile
    if password:
        validate_password(password)
        if current_user.id == user_id:
            user.hashed_password = hash_password(password)
        else:
            raise HTTPException(status_code=403, detail="Admins cannot change other users' passwords")

    # Update role/status if current_user is admin modifying others
    if current_user.role == "admin" and current_user.id != user_id:
        if role and role != user.role:
            _toggle_role_inplace(user)
        if status and status != user.status:
            _toggle_status_inplace(user)

    db.commit()
    db.refresh(user)
    return user


# ================================================================
# 🔹 Delete user
# ================================================================
def delete_user(db: Session, user_id: int) -> dict:
    """
    Delete a user from the database.
    """
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()
    return {"message": f"User {user.nom} deleted successfully"}


# ================================================================
# 🔹 Users statistics
# ================================================================
def count_roles_status(db: Session) -> dict:
    """
    Count users by role and status for admin dashboard.
    """
    total = db.query(User).count()
    active = db.query(User).filter(User.status == "active").count()
    suspended = db.query(User).filter(User.status == "suspended").count()
    admins = db.query(User).filter(User.role == "admin").count()
    users = db.query(User).filter(User.role == "user").count()

    return {
        "total": total,
        "active": active,
        "suspended": suspended,
        "admins": admins,
        "users": users
    }
