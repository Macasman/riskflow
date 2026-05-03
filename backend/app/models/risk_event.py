from sqlalchemy import Column, String, DateTime, Float, Integer, Text, JSON
from sqlalchemy.sql import func
from datetime import datetime
from ..core.database import Base

class RiskEvent(Base):
    __tablename__ = "risk_events"

    id = Column(String(36), primary_key=True)
    event_type = Column(String(50), nullable=False, index=True)
    account_id = Column(String(50), nullable=False, index=True)
    customer_document = Column(String(20), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    destination_document = Column(String(20), nullable=True)
    device_id = Column(String(255), nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(Text, nullable=True)
    event_metadata = Column("metadata", JSON, nullable=True)  # Additional metadata
    correlation_id = Column(String(36), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
