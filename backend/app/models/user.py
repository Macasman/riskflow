from sqlalchemy import Column, String, DateTime, Boolean, Integer, Enum, Text
from sqlalchemy.sql import func
from datetime import datetime
import enum
from ..core.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    RISK_MANAGER = "RISK_MANAGER"
    RISK_ANALYST = "RISK_ANALYST"
    VIEWER = "VIEWER"

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.VIEWER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
