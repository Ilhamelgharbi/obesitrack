# app/auth/utils.py
from passlib.context import CryptContext
from fastapi import HTTPException
import re
from typing import Set

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ----------------------------
# Password hashing
# ----------------------------
def hash_password(password: str) -> str:
    """Hash a plain password using bcrypt."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify that a plain password matches its hash."""
    return pwd_context.verify(plain_password, hashed_password)

# ----------------------------
# Password validation rules
# ----------------------------
def validate_password(password: str) -> bool:
    """
    Validate password complexity.
    Rules:
    - Min 12, Max 128 chars
    - Must include uppercase, lowercase, digit
    - At least 2 special characters
    - No spaces
    - Not too common or trivial sequences
    """
    def fail(detail: str):
        raise HTTPException(status_code=400, detail=detail)

    common_passwords = {"password123", "admin123", "12345678", "qwerty123", "bibreader123"}
    if password.lower() in common_passwords:
        fail("Mot de passe trop commun.")

    if len(password) < 12:
        fail("Mot de passe trop court (min 12).")
    if len(password) > 128:
        fail("Mot de passe trop long (max 128).")

    if not re.search(r"[A-Z]", password):
        fail("Doit contenir au moins une majuscule.")
    if not re.search(r"[a-z]", password):
        fail("Doit contenir au moins une minuscule.")
    if not re.search(r"\d", password):
        fail("Doit contenir au moins un chiffre.")

    special_set: Set[str] = set("!@#$%^&*(),.?\":{}|<>")
    special_count = sum(1 for ch in password if ch in special_set)
    if special_count < 2:
        fail("Doit contenir au moins 2 caractères spéciaux.")

    if re.search(r"\s", password):
        fail("Ne doit pas contenir d'espaces.")

    common_patterns = [r"123", r"abc", r"qwe", r"xyz", r"000", r"111", r"222"]
    if any(re.search(pattern, password.lower()) for pattern in common_patterns):
        fail("Ne doit pas contenir de séquences simples.")

    return True
