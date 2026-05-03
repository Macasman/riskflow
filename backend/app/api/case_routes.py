from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
import uuid
import logging

from ..core.database import get_db
from ..core.security import get_current_user, require_any_role
from ..core.logging import set_correlation_id, reset_correlation_id
from ..models.user import User
from ..models.risk_case import RiskCase
from ..schemas.risk_case import RiskCaseResponse, RiskCaseUpdate, RiskCaseDetailResponse
from ..services.case_service import CaseService
from ..services.audit_service import AuditService
from ..services.event_ingestion_service import EventIngestionService
from ..models.risk_decision import RiskDecision

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/cases", tags=["cases"])

@router.get("/", response_model=dict)
async def list_cases(
    status: str = Query(None),
    risk_level: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List risk cases"""
    cases, total = CaseService.list_cases(
        db,
        status=status,
        risk_level=risk_level,
        skip=skip,
        limit=limit,
    )
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "cases": cases,
    }

@router.get("/{case_id}", response_model=dict)
async def get_case(
    case_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get case details with event information"""
    case = CaseService.get_case(db, case_id)
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found",
        )
    
    # Get event
    event = EventIngestionService.get_event(db, case.event_id)
    
    # Get decision
    decision = db.query(RiskDecision).filter(RiskDecision.event_id == case.event_id).first()
    
    return {
        "id": case.id,
        "event_id": case.event_id,
        "account_id": case.account_id,
        "customer_document": case.customer_document,
        "risk_score": case.risk_score,
        "risk_level": case.risk_level,
        "decision": case.decision,
        "status": case.status.value,
        "assigned_to": case.assigned_to,
        "analyst_decision": case.analyst_decision,
        "analyst_notes": case.analyst_notes,
        "created_at": case.created_at,
        "updated_at": case.updated_at,
        "closed_at": case.closed_at,
        "event": event,
        "triggered_rules": decision.reasons if decision else None,
    }

@router.put("/{case_id}", response_model=RiskCaseResponse)
async def update_case(
    case_id: str,
    case_data: RiskCaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role("ADMIN", "RISK_MANAGER", "RISK_ANALYST")),
):
    """Update case"""
    correlation_id = str(uuid.uuid4())
    set_correlation_id(correlation_id)
    
    try:
        case = CaseService.update_case(
            db,
            case_id,
            status=case_data.status,
            assigned_to=case_data.assigned_to,
            analyst_decision=case_data.analyst_decision,
            analyst_notes=case_data.analyst_notes,
        )
        
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found",
            )
        
        # Audit
        AuditService.log_action(
            db,
            action="CASE_UPDATED",
            entity_type="CASE",
            entity_id=case.id,
            user_id=current_user.id,
            new_value={
                "status": case.status.value,
                "assigned_to": case.assigned_to,
            }
        )
        
        logger.info(f"Case updated: {case_id}")
        
        return case
    finally:
        reset_correlation_id()

@router.post("/{case_id}/assign")
async def assign_case(
    case_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role("ADMIN", "RISK_MANAGER", "RISK_ANALYST")),
):
    """Assign case to analyst"""
    correlation_id = str(uuid.uuid4())
    set_correlation_id(correlation_id)
    
    try:
        case = CaseService.assign_case(db, case_id, current_user.id)
        
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found",
            )
        
        # Audit
        AuditService.log_action(
            db,
            action="CASE_ASSIGNED",
            entity_type="CASE",
            entity_id=case.id,
            user_id=current_user.id,
            new_value={"assigned_to": current_user.id},
        )
        
        logger.info(f"Case assigned to {current_user.id}: {case_id}")
        
        return {"message": "Case assigned successfully"}
    finally:
        reset_correlation_id()

@router.post("/{case_id}/close")
async def close_case(
    case_id: str,
    analyst_decision: str = Query(...),
    analyst_notes: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role("ADMIN", "RISK_MANAGER", "RISK_ANALYST")),
):
    """Close case with decision"""
    correlation_id = str(uuid.uuid4())
    set_correlation_id(correlation_id)
    
    try:
        case = CaseService.close_case(
            db,
            case_id,
            analyst_decision,
            analyst_notes,
        )
        
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found",
            )
        
        # Audit
        AuditService.log_action(
            db,
            action="CASE_CLOSED",
            entity_type="CASE",
            entity_id=case.id,
            user_id=current_user.id,
            new_value={
                "status": case.status.value,
                "analyst_decision": case.analyst_decision,
            },
        )
        
        logger.info(f"Case closed: {case_id}")
        
        return {"message": "Case closed successfully"}
    finally:
        reset_correlation_id()
