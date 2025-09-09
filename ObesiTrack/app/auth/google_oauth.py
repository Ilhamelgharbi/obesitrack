# app/auth/google_service.py

from urllib.parse import urlencode
from typing import Dict, Any
import requests
from fastapi import HTTPException
from app.config import settings

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"

SCOPES = ["openid", "email", "profile"]


def build_google_authorize_url(state: str = "login", prompt: str = "consent") -> str:
    """
    Build the Google OAuth authorization URL.
    - state: used for CSRF protection / flow identification
    - prompt: "consent" ensures refresh_token is always returned
              "select_account" allows account switching
    """
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "include_granted_scopes": "true",
        "state": state,
        "prompt": prompt,
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"


def exchange_code_for_tokens(code: str) -> Dict[str, Any]:
    """
    Exchange an authorization code for access & refresh tokens.
    """
    data = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }
    try:
        r = requests.post(GOOGLE_TOKEN_URL, data=data, timeout=15)
        r.raise_for_status()
    except requests.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Failed to exchange code: {str(e)}")

    return r.json()


def get_google_userinfo(access_token: str) -> Dict[str, Any]:
    """
    Fetch user profile info from Google using the access token.
    """
    try:
        r = requests.get(
            GOOGLE_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=15
        )
        r.raise_for_status()
    except requests.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch Google user info: {str(e)}")

    return r.json()
