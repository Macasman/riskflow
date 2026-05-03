import uuid
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from ..models.audit_log import AuditLog
from ..core.logging import get_correlation_id

logger = logging.getLogger(__name__)

class AuditService:
    @staticmethod
    def log_action(
        db: Session,
        action: str,
        entity_type: str,
        entity_id: str,
        user_id: Optional[str] = None,
        old_value: Optional[Dict[str, Any]] = None,
        new_value: Optional[Dict[str, Any]] = None,
        details: Optional[str] = None,
    ) -> AuditLog:
        """Log an action to audit trail"""
        audit_id = str(uuid.uuid4())
        correlation_id = get_correlation_id()
        
        now = datetime.utcnow()
        audit_log = AuditLog(
            id=audit_id,
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_value=old_value,
            new_value=new_value,
            correlation_id=correlation_id,
            details=details,
            created_at=now,
        )
        
        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)
        
        logger.info(
            f"Audit log created",
            extra={
                "action": action,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "user_id": user_id,
                "correlation_id": correlation_id,
            }
        )
        
        return audit_log
