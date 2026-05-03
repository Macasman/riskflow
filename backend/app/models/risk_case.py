from sqlalchemy import Column, String, DateTime, Integer, Enum, Text, ForeignKey
from sqlalchemy.sql import func
from datetime import datetime
import enum
from ..core.database import Base

class CaseStatus(str, enum.Enum):
    OPEN = "OPEN"
    IN_REVIEW = "IN_REVIEW"
    APPROVED = "APPROVED"
    BLOCKED = "BLOCKED"
    FALSE_POSITIVE = "FALSE_POSITIVE"
    FRAUD_CONFIRMED = "FRAUD_CONFIRMED"
    CLOSED = "CLOSED"

class RiskCase(Base):
    __tablename__ = "risk_cases"

    id = Column(String(36), primary_key=True)
    event_id = Column(String(36), nullable=False, index=True)
    account_id = Column(String(50), nullable=False, index=True)
    customer_document = Column(String(20), nullable=False, index=True)
    risk_score = Column(Integer, nullable=False)
    risk_level = Column(String(20), nullable=False)
    decision = Column(String(50), nullable=False)
    status = Column(Enum(CaseStatus), default=CaseStatus.OPEN, nullable=False, index=True)
    assigned_to = Column(String(36), nullable=True)  # User ID
    analyst_decision = Column(String(50), nullable=True)
    analyst_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    closed_at = Column(DateTime(timezone=True), nullable=True)
