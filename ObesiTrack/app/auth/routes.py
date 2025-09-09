# ================================================================
# Author: Ilham
# Authentication Routes
# ================================================================

from typing import Optional
from fastapi import (
    APIRouter, Depends, HTTPException, Body, Request, Query, Form
)
from fastapi.params import Cookie
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordBearer
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

# Local imports
from app.database.db import get_db
from app.auth.schemas import UserCreate, UserLogin, Token
from app.auth.models import User
from app.auth.services import (
    register_user, authenticate_user, logout_user,
    refresh_user_token, login_with_google
)
from app.auth.dependencies import get_current_user_optional
from app.auth.google_oauth import (
    build_google_authorize_url, exchange_code_for_tokens, get_google_userinfo
)
from app.auth.utils import verify_password


# Router configuration
router = APIRouter(tags=["Authentication"])
templates = Jinja2Templates(directory="../frontend/templates")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


# ----------------------------
# 1️⃣ Registration
# ----------------------------
@router.get("/register", response_class=HTMLResponse)
async def register_form(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    if current_user:
        return RedirectResponse(url="/dashboard", status_code=302)
    return templates.TemplateResponse("auth/register.html", {"request": request})


@router.post("/register")
async def register_route(
    request: Request,
    nom: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    if password != confirm_password:
        return templates.TemplateResponse(
            "auth/register.html",
            {"request": request, "error_message": "Passwords do not match.", "nom": nom, "email": email}
        )

    user_data = UserCreate(
        nom=nom,
        email=email,
        password=password,
        confirm_password=confirm_password
    )

    try:
        register_user(db, user_data)
        return RedirectResponse(url="/login?registered=true", status_code=303)
    except ValueError as e:
        return templates.TemplateResponse(
            "auth/register.html",
            {"request": request, "error_message": str(e), "nom": nom, "email": email}
        )


# ----------------------------
# 2️⃣ Login
# ----------------------------
@router.get("/login", response_class=HTMLResponse)
async def login_form(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
    error: Optional[str] = None
):
    if current_user:
        return RedirectResponse(url="/dashboard", status_code=302)
    return templates.TemplateResponse("auth/login.html", {"request": request, "error_message": error})


@router.post("/login")
def login_post(
    request: Request,
    db: Session = Depends(get_db),
    username: str = Form(...),
    password: str = Form(...)
):
    email_error, password_error = None, None

    user_obj = db.query(User).filter(User.email == username).first()
    if not user_obj:
        email_error = "No user found with this email"
        return templates.TemplateResponse(
            "auth/login.html",
            {"request": request, "email_error": email_error, "password_error": password_error}
        )

    if not verify_password(password, user_obj.password_hash):
        password_error = "Invalid password"
        return templates.TemplateResponse(
            "auth/login.html",
            {"request": request, "email_error": email_error, "password_error": password_error}
        )

    login_data = UserLogin(email=username, password=password)
    token_bundle = authenticate_user(db, login_data)

    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie("access_token", token_bundle.access_token, httponly=True, samesite="Strict", secure=True)
    response.set_cookie("refresh_token", token_bundle.refresh_token, httponly=True, samesite="Strict", secure=True)
    return response


# ----------------------------
# 3️⃣ Logout
# ----------------------------
@router.post("/logout-form")
def logout_form(
    db: Session = Depends(get_db),
    access_token: Optional[str] = Cookie(None),
    refresh_token: Optional[str] = Form(None)
):
    if not access_token or not refresh_token:
        return RedirectResponse("/login", status_code=302)

    logout_user(db, access_token, refresh_token)

    response = RedirectResponse("/login?message=logout_success", status_code=303)
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return response


# ----------------------------
# 4️⃣ Refresh Token
# ----------------------------
@router.post("/refresh", response_model=Token, summary="Refresh access token")
def refresh(
    refresh_token: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    return refresh_user_token(db, refresh_token)


# ----------------------------
# 5️⃣ Google OAuth2
# ----------------------------
@router.get("/api/auth/google/login", summary="Start Google OAuth login")
async def google_login():
    url = build_google_authorize_url(state="login")
    return RedirectResponse(url)


@router.get("/api/auth/google/callback", summary="Google OAuth2 callback")
async def google_callback(
    request: Request,
    code: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code")

    tokens = exchange_code_for_tokens(code)
    access_token = tokens.get("access_token")
    if not access_token:
        raise HTTPException(status_code=400, detail="No access token from Google")

    profile = get_google_userinfo(access_token)

    try:
        token_bundle = login_with_google(db, profile, auto_register=False)
        response = RedirectResponse(url="/dashboard")
        response.set_cookie("access_token", token_bundle.access_token, httponly=True, samesite="Strict", secure=True)
        response.set_cookie("refresh_token", token_bundle.refresh_token, httponly=True, samesite="Strict", secure=True)
        return response
    except ValueError as e:
        return RedirectResponse(url=f"/login?error={str(e)}")




