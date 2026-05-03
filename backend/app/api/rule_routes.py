from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
import uuid
import logging
from datetime import datetime

from ..core.database import get_db
from ..core.security import get_current_user, require_any_role
from ..core.logging import set_correlation_id, reset_correlation_id
from ..models.user import User
from ..models.risk_rule import RiskRule
from ..schemas.risk_rule import RiskRuleCreate, RiskRuleUpdate, RiskRuleResponse
from ..services.audit_service import AuditService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/rules", tags=["rules"])

@router.post("/", response_model=RiskRuleResponse)
async def create_rule(
    rule_data: RiskRuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role("ADMIN", "RISK_MANAGER")),
):
    """Create a new risk rule"""
    correlation_id = str(uuid.uuid4())
    set_correlation_id(correlation_id)
    
    try:
        rule_id = str(uuid.uuid4())
        
        now = datetime.utcnow()
        rule = RiskRule(
            id=rule_id,
            name=rule_data.name,
            description=rule_data.description,
            event_type=rule_data.event_type,
            condition_field=rule_data.condition_field,
            operator=rule_data.operator,
            condition_value=rule_data.condition_value,
            risk_points=rule_data.risk_points,
            action=rule_data.action,
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        
        db.add(rule)
        db.commit()
        db.refresh(rule)
        
        # Audit
        AuditService.log_action(
            db,
            action="RULE_CREATED",
            entity_type="RULE",
            entity_id=rule.id,
            user_id=current_user.id,
            new_value={
                "name": rule.name,
                "event_type": rule.event_type,
                "risk_points": rule.risk_points,
                "action": rule.action,
            }
        )
        
        logger.info(f"Rule created: {rule.id}")
        
        return rule
    finally:
        reset_correlation_id()

@router.get("/", response_model=dict)
async def list_rules(
    is_active: bool = Query(None),
    event_type: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List risk rules"""
    query = db.query(RiskRule)
    
    if is_active is not None:
        query = query.filter(RiskRule.is_active == is_active)
    
    if event_type:
        query = query.filter(RiskRule.event_type == event_type)
    
    query = query.order_by(RiskRule.created_at.desc())
    total = query.count()
    rules = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "rules": [RiskRuleResponse.from_orm(rule).dict() for rule in rules],
    }

@router.get("/{rule_id}", response_model=RiskRuleResponse)
async def get_rule(
    rule_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get rule details"""
    rule = db.query(RiskRule).filter(RiskRule.id == rule_id).first()
    
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule not found",
        )
    
    return rule

@router.put("/{rule_id}", response_model=RiskRuleResponse)
async def update_rule(
    rule_id: str,
    rule_data: RiskRuleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role("ADMIN", "RISK_MANAGER")),
):
    """Update a risk rule"""
    correlation_id = str(uuid.uuid4())
    set_correlation_id(correlation_id)
    
    try:
        rule = db.query(RiskRule).filter(RiskRule.id == rule_id).first()
        
        if not rule:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rule not found",
            )
        
        # Store old value for audit
        old_value = {
            "name": rule.name,
            "event_type": rule.event_type,
            "risk_points": rule.risk_points,
            "action": rule.action,
            "is_active": rule.is_active,
        }
        
        # Update fields
        if rule_data.name is not None:
            rule.name = rule_data.name
        if rule_data.description is not None:
            rule.description = rule_data.description
        if rule_data.event_type is not None:
            rule.event_type = rule_data.event_type
        if rule_data.condition_field is not None:
            rule.condition_field = rule_data.condition_field
        if rule_data.operator is not None:
            rule.operator = rule_data.operator
        if rule_data.condition_value is not None:
            rule.condition_value = rule_data.condition_value
        if rule_data.risk_points is not None:
            rule.risk_points = rule_data.risk_points
        if rule_data.action is not None:
            rule.action = rule_data.action
        if rule_data.is_active is not None:
            rule.is_active = rule_data.is_active

        rule.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(rule)
        
        # Audit
        AuditService.log_action(
            db,
            action="RULE_UPDATED",
            entity_type="RULE",
            entity_id=rule.id,
            user_id=current_user.id,
            old_value=old_value,
            new_value={
                "name": rule.name,
                "event_type": rule.event_type,
                "risk_points": rule.risk_points,
                "action": rule.action,
                "is_active": rule.is_active,
            }
        )
        
        logger.info(f"Rule updated: {rule.id}")
        
        return rule
    finally:
        reset_correlation_id()

@router.delete("/{rule_id}")
async def delete_rule(
    rule_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role("ADMIN", "RISK_MANAGER")),
):
    """Delete a risk rule"""
    correlation_id = str(uuid.uuid4())
    set_correlation_id(correlation_id)
    
    try:
        rule = db.query(RiskRule).filter(RiskRule.id == rule_id).first()
        
        if not rule:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rule not found",
            )
        
        db.delete(rule)
        db.commit()
        
        # Audit
        AuditService.log_action(
            db,
            action="RULE_DELETED",
            entity_type="RULE",
            entity_id=rule.id,
            user_id=current_user.id,
            old_value={
                "name": rule.name,
                "event_type": rule.event_type,
                "risk_points": rule.risk_points,
                "action": rule.action,
            }
        )
        
        logger.info(f"Rule deleted: {rule_id}")
        
        return {"message": "Rule deleted successfully"}
    finally:
        reset_correlation_id()
