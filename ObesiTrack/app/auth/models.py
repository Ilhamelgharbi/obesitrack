# Author: Ilham
# Models for authentication and user management
# Contains: User model for authentication
# app/models/user.py

import datetime
from sqlalchemy import Boolean, Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy import Enum as SQLAlchemyEnum
from app.database.db import Base
from app.auth.schemas import RoleEnum, StatusEnum

class User(Base):
    __tablename__ = "users"  # changed table name

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=True)
    role = Column(SQLAlchemyEnum(RoleEnum, native_enum=False), default=RoleEnum.user, nullable=False)
    status = Column(SQLAlchemyEnum(StatusEnum, native_enum=False), default=StatusEnum.active, nullable=False)
    google_id = Column(String, unique=True, nullable=True)
    email_verified = Column(Boolean, default=False, nullable=False)
    date_inscription = Column(DateTime(timezone=True), server_default=func.now())
  
    # # Relations (if needed in future)
    # livres = relationship("Livre", back_populates="user")
    # reservations = relationship("Reservation", back_populates="user")
    # emprunts = relationship("Emprunt", back_populates="user")
    # historique_emprunts = relationship("HistoriqueEmprunt", back_populates="user")
    # notifications = relationship("Notification", back_populates="user")


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String, unique=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
