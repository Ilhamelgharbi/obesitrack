# app/user_management/routes_user.py
# Author: Ilham
# Combined User Management Routes (Admin + User)
# -----------------------------------------------

from typing import Optional
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime

from app.database.db import get_db
from app.auth.models import User, RoleEnum, StatusEnum
from app.auth.schemas import UserCreate
from app.auth.services import register_user, get_user_by_id
from app.auth.dependencies import login_required, admin_required, user_required
from app.user_management.services import (
    update_user_profile, delete_user, _toggle_status_inplace,
    count_roles_status, get_all_users
)


from app.auth.utils import hash_password, validate_password

# Routers and Templates
router = APIRouter(tags=["User Management"])
templates = Jinja2Templates(directory="../frontend/templates")

# =========================
# ADMIN ROUTES
# =========================
admin_router = APIRouter(prefix="/admin", tags=["Admin"])

@admin_router.get("/dashboard")
def admin_dashboard(request: Request, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
    return templates.TemplateResponse(
        "admin/dashboard.html",
        {
            "request": request,
            "user": current_user
        }
    )

@admin_router.get("/gestion-users")
def admin_list_users(request: Request, db: Session = Depends(get_db),
                     current_user: User = Depends(admin_required)):
    """
    List all users (admins + regular users)
    """
    admin = current_user
    users = get_all_users(db)
    return templates.TemplateResponse(
        "admin/gestion-users.html",
        {"request": request, "users": users, "user": admin}
    )


@admin_router.get("/user/{id}", response_class=HTMLResponse)
def admin_view_user(id: int, request: Request, db: Session = Depends(get_db),
                    current_user: User = Depends(admin_required)):
    user = get_user_by_id(db, id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    # emprunts = handle_service_error(list_emprunts, db, adherent_id=user.id)
    # borrowed_books_data = prepare_borrowed_books(emprunts)

    return templates.TemplateResponse(
        "admin/user-profile.html",
        {"request": request, "user_viewed": user, "user": current_user}
    )


@admin_router.post("/user/update/{id}")
def admin_update_user(id: int, nom: str = Form(...), email: str = Form(...),
                      role: Optional[str] = Form(None), status: Optional[str] = Form(None),
                      next: Optional[str] = Form(None), db: Session = Depends(get_db),
                      current_user: User = Depends(admin_required)):
    try:
        update_user_profile(db, user_id=id, nom=nom, email=email, password=None,
                            role=role, status=status, current_user=current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return RedirectResponse(url=next or "/admin/gestion-users", status_code=303)


@admin_router.post("/user/toggle-status/{id}")
def admin_toggle_status(id: int, db: Session = Depends(get_db),
                        current_user: User = Depends(admin_required)):
    user = get_user_by_id(db, id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    try:
        _toggle_status_inplace(user)
        db.commit()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return RedirectResponse(url="/admin/gestion-users", status_code=303)


@admin_router.post("/user/delete/{id}")
def admin_delete_user(id: int, db: Session = Depends(get_db),
                      current_user: User = Depends(admin_required)):
    try:
        delete_user(db, id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return RedirectResponse(url="/admin/gestion-users", status_code=303)


@admin_router.get("/user/create")
def admin_create_form(request: Request, db: Session = Depends(get_db),
                      current_user: User = Depends(admin_required)):
    users = get_all_users(db)
    return templates.TemplateResponse(
        "admin/gestion-users.html",
        {"request": request, "user": current_user, "users": users}
    )


@admin_router.post("/user/create")
def admin_create_user(nom: str = Form(...), email: str = Form(...),
                      db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
    default_password = "User2025@@@@"
    user_data = UserCreate(nom=nom, email=email, password=default_password, confirm_password=default_password)
    try:
        register_user(db, user_data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return RedirectResponse("/admin/gestion-users", status_code=303)


@admin_router.get("/profile")
def admin_profile(request: Request, db: Session = Depends(get_db),
                  current_user: User = Depends(admin_required)):
    stats = count_roles_status(db)
    return templates.TemplateResponse(
        "admin/profile.html",
        {"request": request, "stats": stats, "user": current_user}
    )

# =========================
# USER ROUTES
# =========================
user_router = APIRouter(prefix="/user", tags=["User"])


@user_router.get("/dashboard")
def user_dashboard(request: Request, db: Session = Depends(get_db), current_user: User = Depends(user_required)):
    return templates.TemplateResponse(
        "user/dashboard.html",
        {
            "request": request,
            "user": current_user
        }
    )


@user_router.get("/profile")
def user_profile(request: Request, db: Session = Depends(get_db),
                 current_user: User = Depends(user_required)):
    stats = count_roles_status(db)
    return templates.TemplateResponse(
        "user/profile.html",
        {"request": request, "stats": stats, "user": current_user}
    )

# =========================
# COMMON PROFILE UPDATE
# =========================
@router.post("/profile/update")
def update_profile(
    nom: str = Form(...),
    email: str = Form(...),
    password: Optional[str] = Form(None),
    confirm_password: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(login_required)
):
    """
    Update profile for any logged-in user (admin or adherent)
    - Handles optional password update
    """
    if password and password != confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")

    # Update name/email
    current_user.nom = nom
    current_user.email = email

    # Update password if provided
    if password:
        validate_password(password)
        current_user.hashed_password = hash_password(password)

    db.commit()
    db.refresh(current_user)

    # Redirect based on role
    if current_user.role == RoleEnum.admin:
        return RedirectResponse("/admin/profile", status_code=303)
    return RedirectResponse("/user/profile", status_code=303)
