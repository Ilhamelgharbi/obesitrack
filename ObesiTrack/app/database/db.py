# Author: Ilham
# Database configuration
# Contains: SessionLocal, engine, Base configuration, and Redis client

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError
from app.config.settings import (
    POSTGRES_USER,
    POSTGRES_PASSWORD,
    POSTGRES_DB,
    POSTGRES_HOST,
    POSTGRES_PORT,
)
# import redis
import sys

# ------------------------
# PostgreSQL Configuration
# ------------------------
DATABASE_URL = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
    # Test connection
    with engine.connect() as conn:
        print("✅ PostgreSQL connection successful")
except OperationalError as e:
    print("❌ Error connecting to PostgreSQL:", e)
    sys.exit(1)

def get_db():
    """Yield a database session for dependency injection in FastAPI routes"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Create all tables defined in SQLAlchemy models"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Tables created successfully")
    except Exception as e:
        print("❌ Error creating tables:", e)



