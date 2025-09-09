# app/config/settings.py
from dotenv import load_dotenv
import os
from pathlib import Path

# ----------------------------
# Load .env file
# ----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / "app" / "config" / ".env"
load_dotenv(ENV_FILE)

# ----------------------------
# PostgreSQL settings
# ----------------------------
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "2001casa")
POSTGRES_DB = os.getenv("POSTGRES_DB", "obesitrack")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5433")

# ----------------------------
# JWT settings
# ----------------------------
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "fake-secret-key-change-this")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

# Access token: in minutes (used for expiration calculation)
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

# Refresh token: in minutes (you can convert to days in code if needed)
REFRESH_TOKEN_EXPIRE_MINUTES = int(os.getenv("REFRESH_TOKEN_EXPIRE_MINUTES", 20160))  # 14 days

# Convenience: also provide duration in seconds for JWT encoding
ACCESS_TOKEN_EXPIRE_SECONDS = ACCESS_TOKEN_EXPIRE_MINUTES * 60
REFRESH_TOKEN_EXPIRE_SECONDS = REFRESH_TOKEN_EXPIRE_MINUTES * 60

# ----------------------------
# Admin credentials (for first admin creation)
# ----------------------------
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@example.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "SuperSecurePassword123!")

EMAIL_FROM = os.getenv("EMAIL_FROM", "noreply@example.com")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "emailpassword123")

# ----------------------------
# Google OAuth settings
# ----------------------------
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "1234567890-fakeclientid.apps.googleusercontent.com")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "fake-google-secret-key")
GOOGLE_REDIRECT_URI = os.getenv(
    "GOOGLE_REDIRECT_URI",
    "http://127.0.0.1:8000/api/auth/google/callback"
)

