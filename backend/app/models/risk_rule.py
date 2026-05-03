from sqlalchemy import Column, String, DateTime, Boolean, Integer, Float, Enum, Text
from sqlalchemy.sql import func
from datetime import datetime
import enum
from ..core.database import Base

class RuleAction(str, enum.Enum):
    APPROVE = "APPROVE"
    MONITOR = "MONITOR"
    STEP_UP = "STEP_UP"
    HOLD_TRANSACTION = "HOLD_TRANSACTION"
    BLOCK_ACCOUNT = "BLOCK_ACCOUNT"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    DENY = "DENY"

class RuleOperator(str, enum.Enum):
    EQUALS = "EQUALS"
    NOT_EQUALS = "NOT_EQUALS"
    GREATER_THAN = "GREATER_THAN"
    LESS_THAN = "LESS_THAN"
    CONTAINS = "CONTAINS"
    GREATER_THAN_OR_EQUAL = "GREATER_THAN_OR_EQUAL"
    LESS_THAN_OR_EQUAL = "LESS_THAN_OR_EQUAL"

class RiskRule(Base):
    __tablename__ = "risk_rules"

    id = Column(String(36), primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    event_type = Column(String(50), nullable=False, index=True)
    condition_field = Column(String(255), nullable=True)
    operator = Column(Enum(RuleOperator), nullable=True)
    condition_value = Column(String(500), nullable=True)
    risk_points = Column(Integer, nullable=False, default=0)
    action = Column(Enum(RuleAction), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
