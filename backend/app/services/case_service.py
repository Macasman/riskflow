import uuid
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from typing import List, Optional
from ..models.risk_case import RiskCase, CaseStatus
from ..models.risk_event import RiskEvent
from ..models.risk_decision import RiskDecision, Decision
from ..core.logging import get_correlation_id

logger = logging.getLogger(__name__)

class CaseService:
    @staticmethod
    def create_case_for_decision(
        db: Session,
        event: RiskEvent,
        risk_decision: RiskDecision
    ) -> Optional[RiskCase]:
        """Create a case automatically if decision requires it"""
        # Cases are created for HIGH and CRITICAL risk levels
        if risk_decision.risk_level not in ["HIGH", "CRITICAL"]:
            return None
        
        case_id = str(uuid.uuid4())
        correlation_id = get_correlation_id()
        
        risk_case = RiskCase(
            id=case_id,
            event_id=event.id,
            account_id=event.account_id,
            customer_document=event.customer_document,
            risk_score=risk_decision.risk_score,
            risk_level=risk_decision.risk_level,
            decision=str(risk_decision.decision),
            status=CaseStatus.OPEN,
        )
        
        db.add(risk_case)
        db.commit()
        db.refresh(risk_case)
        
        logger.info(
            f"Case created automatically",
            extra={
                "case_id": case_id,
                "event_id": event.id,
                "risk_level": risk_decision.risk_level,
                "correlation_id": correlation_id,
            }
        )
        
        return risk_case
    
    @staticmethod
    def get_case(db: Session, case_id: str) -> Optional[RiskCase]:
        """Get case by ID"""
        return db.query(RiskCase).filter(RiskCase.id == case_id).first()
    
    @staticmethod
    def list_cases(
        db: Session,
        status: Optional[str] = None,
        risk_level: Optional[str] = None,
        event_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[List[RiskCase], int]:
        """List cases with optional filters"""
        query = db.query(RiskCase)
        
        if status:
            query = query.filter(RiskCase.status == status)
        
        if risk_level:
            query = query.filter(RiskCase.risk_level == risk_level)
        
        total = query.count()
        
        cases = query.order_by(desc(RiskCase.created_at)).offset(skip).limit(limit).all()
        
        return cases, total
    
    @staticmethod
    def update_case(
        db: Session,
        case_id: str,
        status: Optional[str] = None,
        assigned_to: Optional[str] = None,
        analyst_decision: Optional[str] = None,
        analyst_notes: Optional[str] = None,
    ) -> Optional[RiskCase]:
        """Update case details"""
        case = CaseService.get_case(db, case_id)
        
        if not case:
            return None
        
        if status:
            case.status = status
            if status == CaseStatus.CLOSED or status == "CLOSED":
                case.closed_at = datetime.utcnow()
        
        if assigned_to:
            case.assigned_to = assigned_to
        
        if analyst_decision:
            case.analyst_decision = analyst_decision
        
        if analyst_notes is not None:
            case.analyst_notes = analyst_notes
        
        db.commit()
        db.refresh(case)
        
        return case
    
    @staticmethod
    def assign_case(db: Session, case_id: str, user_id: str) -> Optional[RiskCase]:
        """Assign case to analyst"""
        return CaseService.update_case(db, case_id, assigned_to=user_id, status=CaseStatus.IN_REVIEW)
    
    @staticmethod
    def close_case(db: Session, case_id: str, analyst_decision: str, analyst_notes: Optional[str] = None) -> Optional[RiskCase]:
        """Close case with decision"""
        return CaseService.update_case(
            db,
            case_id,
            status=CaseStatus.CLOSED,
            analyst_decision=analyst_decision,
            analyst_notes=analyst_notes,
        )
