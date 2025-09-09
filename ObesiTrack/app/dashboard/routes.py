# app/dashboard/routes.py
from datetime import datetime

from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.auth.dependencies import get_current_user_optional, login_required , admin_required
from app.auth.models import RoleEnum

router = APIRouter(tags=["Dashboard"])
templates = Jinja2Templates(directory="../frontend/templates")  # Jinja2 templates folder



# ----------------------------
# Dashboard
# ----------------------------
@router.get("/dashboard")
def dashboard(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)

    if not user:
        return templates.TemplateResponse("public/home.html", {"request": request})

    if user.role == RoleEnum.admin:
        return RedirectResponse(url="/admin/dashboard")
    else:
       return RedirectResponse(url="/user/dashboard")

@router.get("/home")
async def home(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    return templates.TemplateResponse("user/home.html", {"request": request, "user": user})

# ----------------------------
# Profile
# ----------------------------
@router.get("/profile")
def profile(request: Request, db: Session = Depends(get_db)):
    user = login_required(request, db)

    if user.role == RoleEnum.admin:
        return RedirectResponse(url="/admin/profile")
    else:
        return RedirectResponse(url="/user/profile")


# ----------------------------
# User Management (Admin only)
# ----------------------------
@router.get("/users")
def user_management(request: Request, db: Session = Depends(get_db)):
    user = login_required(request, db)

    if user.role != RoleEnum.admin:
        return templates.TemplateResponse("user/dashboard.html", {"request": request, "user": user, "error": "Access denied"})

    # Fetch users from DB (example)
    users = db.query(RoleEnum).all()  # Replace with real user query
    return templates.TemplateResponse("admin/users.html", {"request": request, "user": user, "users": users})


# ----------------------------
# History / Logs
# ----------------------------
@router.get("/history")
def history(request: Request, db: Session = Depends(get_db)):
    user = login_required(request, db)

    if user.role == RoleEnum.admin:
        # Admin sees all history
        history_records = []  # Replace with DB query
        return templates.TemplateResponse("admin/history.html", {"request": request, "user": user, "history": history_records})
    else:
        # User sees only own history
        history_records = []  # Replace with DB query filtered by user.id
        return templates.TemplateResponse("user/history.html", {"request": request, "user": user, "history": history_records})


# ----------------------------
# Predictions / Analytics
# ----------------------------
@router.get("/predictions")
def predictions(request: Request, db: Session = Depends(get_db)):
    user = login_required(request, db)

    if user.role == RoleEnum.admin:
        predictions_data = []  # Admin view
        return templates.TemplateResponse("admin/predictions.html", {"request": request, "user": user, "predictions": predictions_data})
    else:
        predictions_data = []  # User view
        return templates.TemplateResponse("user/predictions.html", {"request": request, "user": user, "predictions": predictions_data})
