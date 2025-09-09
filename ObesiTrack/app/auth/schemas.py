# Author: Ilham
# Pydantic schemas for authentication
# Contains: Register, Login, Token, and Profile schemas

from pydantic import BaseModel, EmailStr, constr, Field, field_validator
from datetime import datetime
from enum import Enum
from typing import Annotated, Optional
import re

# ----------------------------
# Enums: User roles and statuses
# ----------------------------
class RoleEnum(str, Enum):
    admin = "admin"        # Admin user
    user = "user"          # Normal user/member

class StatusEnum(str, Enum):
    active = "active"        # User can login
    suspended = "suspended"  # Blocked or restricted

# ----------------------------
# Schema for creating/registering a new user
# ----------------------------
class UserCreate(BaseModel):
    # Full name with validation: at least 2 chars, max 100
    nom: Annotated[str, constr(min_length=2, max_length=100)] = Field(
        ..., 
        description="Nom complet de l'utilisateur"
    )
    # Email must be a valid email format
    email: EmailStr = Field(
        ..., 
        description="Adresse email valide"
    )
    # Password with minimum 12 chars for security
    password: Annotated[str, constr(min_length=12, max_length=128)] = Field(
        ..., 
        description="Mot de passe sécurisé"
    )
    # Confirmation of password (must match `password`)
    confirm_password: Annotated[str, constr(min_length=12, max_length=128)] = Field(
        ..., 
        description="Confirmation du mot de passe"
    )

    # ----------------------------
    # Validators
    # ----------------------------
    @field_validator('nom')
    @classmethod
    def sanitize_nom(cls, v):
        if isinstance(v, str):
            v = " ".join(v.split())
            v = re.sub(r'[^a-zA-ZÀ-ÿ\s-]', '', v)
            return v.strip()
        return v

    @field_validator('email')
    @classmethod
    def normalize_email(cls, v):
        if isinstance(v, str):
            return v.lower().strip()
        return v

    @field_validator('confirm_password')
    @classmethod
    def passwords_match(cls, v, info):
        password = info.data.get('password')
        if password and v != password:
            raise ValueError("Les mots de passe ne correspondent pas")
        return v

    class Config:
        extra = "forbid"
        str_strip_whitespace = True
        validate_assignment = True

# ----------------------------
# Schema for returning a user (output)
# ----------------------------
class UserOut(BaseModel):
    id: int
    nom: str
    email: EmailStr
    role: RoleEnum = Field(default=RoleEnum.user)
    status: StatusEnum = Field(default=StatusEnum.active)
    date_inscription: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "nom": "John Doe",
                "email": "john.doe@example.com",
                "role": "user",
                "status": "active",
                "date_inscription": "2025-08-12T10:00:00"
            }
        }

# ----------------------------
# Schema for login
# ----------------------------
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# ----------------------------
# Schema for JWT tokens
# ----------------------------
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_role: str

# ----------------------------
# Schema for data extracted from a JWT
# ----------------------------
class TokenData(BaseModel):
    user_id: Optional[int] = None
    is_admin: bool = False

# ----------------------------
# Schema for requesting token refresh
# ----------------------------
class RefreshTokenRequest(BaseModel):
    refresh_token: str
