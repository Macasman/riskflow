import uuid
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from ..models.risk_event import RiskEvent
from ..schemas.risk_event import RiskEventCreate
from ..core.logging import get_correlation_id

logger = logging.getLogger(__name__)

class EventIngestionService:
    @staticmethod
    def ingest_event(db: Session, event_data: RiskEventCreate) -> RiskEvent:
        """Ingest and persist a risk event"""
        event_id = str(uuid.uuid4())
        correlation_id = get_correlation_id()
        
        risk_event = RiskEvent(
            id=event_id,
            event_type=event_data.event_type,
            account_id=event_data.account_id,
            customer_document=event_data.customer_document,
            amount=event_data.amount,
            destination_document=event_data.destination_document,
            device_id=event_data.device_id,
            ip_address=event_data.ip_address,
            user_agent=event_data.user_agent,
            event_metadata=event_data.metadata,
            correlation_id=correlation_id,
            created_at=datetime.utcnow(),
        )
        
        db.add(risk_event)
        db.commit()
        db.refresh(risk_event)
        
        logger.info(
            f"Event ingested successfully",
            extra={
                "event_id": event_id,
                "event_type": event_data.event_type,
                "account_id": event_data.account_id,
                "correlation_id": correlation_id,
            }
        )
        
        return risk_event
    
    @staticmethod
    def get_event(db: Session, event_id: str) -> RiskEvent:
        """Get event by ID"""
        return db.query(RiskEvent).filter(RiskEvent.id == event_id).first()
