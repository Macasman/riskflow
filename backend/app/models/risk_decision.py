from sqlalchemy import Column, String, DateTime, Integer, Enum, Text, JSON
from sqlalchemy.sql import func
from datetime import datetime
import enum
from ..core.database import Base

class RiskLevel(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class Decision(str, enum.Enum):
    APPROVE = "APPROVE"
    MONITOR = "MONITOR"
    STEP_UP = "STEP_UP"
    HOLD_TRANSACTION = "HOLD_TRANSACTION"
    BLOCK_ACCOUNT = "BLOCK_ACCOUNT"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    DENY = "DENY"

class RiskDecision(Base):
    __tablename__ = "risk_decisions"

    id = Column(String(36), primary_key=True)
    event_id = Column(String(36), nullable=False, index=True)
    risk_score = Column(Integer, nullable=False)
    risk_level = Column(Enum(RiskLevel), nullable=False)
    decision = Column(Enum(Decision), nullable=False)
    triggered_rules = Column(JSON, nullable=False)  # List of rule IDs
    reasons = Column(JSON, nullable=True)  # List of reasons
    correlation_id = Column(String(36), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
