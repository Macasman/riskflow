from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
import logging

from ..core.database import get_db
from ..core.security import get_current_user, require_any_role
from ..core.logging import set_correlation_id, reset_correlation_id
from ..models.user import User
from ..models.risk_event import RiskEvent
from ..schemas.risk_event import RiskEventCreate, RiskEventResponse, RiskEventIngestResponse
from ..services.event_ingestion_service import EventIngestionService
from ..services.rule_engine_service import RuleEngineService
from ..services.decision_engine_service import DecisionEngineService
from ..services.case_service import CaseService
from ..services.audit_service import AuditService
import uuid

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/events", tags=["events"])

@router.post("/ingest", response_model=RiskEventIngestResponse)
async def ingest_event(
    event_data: RiskEventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Ingest a risk event and return a consultive decision confirmation."""
    
    # Set correlation ID for this request
    correlation_id = str(uuid.uuid4())
    set_correlation_id(correlation_id)
    
    try:
        # 1. Persist the event
        event = EventIngestionService.ingest_event(db, event_data)
        
        # 2. Get active rules for this event type
        triggered_rules, risk_score = RuleEngineService.evaluate_rules(db, event)
        
        # 3. Create decision
        risk_decision = DecisionEngineService.create_decision(
            db, event.id, risk_score, triggered_rules
        )
        
        # 4. Create case if needed
        case = CaseService.create_case_for_decision(db, event, risk_decision)
        
        # 5. Audit the event ingestion
        AuditService.log_action(
            db,
            action="EVENT_INGESTED",
            entity_type="EVENT",
            entity_id=event.id,
            user_id=current_user.id,
            new_value={
                "event_type": event.event_type,
                "account_id": event.account_id,
                "amount": event.amount,
            }
        )
        
        return {
            "event_id": event.id,
            "status": "RECEIVED",
            "risk_score": risk_decision.risk_score,
            "risk_level": risk_decision.risk_level.value,
            "decision": risk_decision.decision.value,
            "case_created": bool(case),
            "triggered_rules": [
                {
                    "id": rule.id,
                    "name": rule.name,
                    "risk_points": rule.risk_points,
                    "action": rule.action.value,
                }
                for rule in triggered_rules
            ],
            "correlation_id": correlation_id,
        }
    
    finally:
        reset_correlation_id()

@router.get("/list", response_model=dict)
async def list_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all events"""
    query = db.query(RiskEvent).order_by(RiskEvent.created_at.desc())
    total = query.count()
    events = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "events": [
            {
                "id": event.id,
                "event_type": event.event_type,
                "account_id": event.account_id,
                "customer_document": event.customer_document,
                "amount": event.amount,
                "destination_document": event.destination_document,
                "device_id": event.device_id,
                "ip_address": event.ip_address,
                "user_agent": event.user_agent,
                "metadata": event.event_metadata,
                "correlation_id": event.correlation_id,
                "created_at": event.created_at,
            }
            for event in events
        ],
    }

@router.get("/{event_id}", response_model=RiskEventResponse)
async def get_event(
    event_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get event details"""
    event = EventIngestionService.get_event(db, event_id)
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )
    
    return {
        "id": event.id,
        "event_type": event.event_type,
        "account_id": event.account_id,
        "customer_document": event.customer_document,
        "amount": event.amount,
        "destination_document": event.destination_document,
        "device_id": event.device_id,
        "ip_address": event.ip_address,
        "user_agent": event.user_agent,
        "metadata": event.event_metadata,
        "correlation_id": event.correlation_id,
        "created_at": event.created_at,
    }
