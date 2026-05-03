import uuid
import logging
from sqlalchemy.orm import Session
from typing import List, Dict
from ..models.risk_decision import RiskDecision, RiskLevel, Decision
from ..models.risk_rule import RiskRule
from ..core.logging import get_correlation_id

logger = logging.getLogger(__name__)

class DecisionEngineService:
    @staticmethod
    def calculate_risk_level(risk_score: int) -> RiskLevel:
        """Calculate risk level based on score
        
        0-300: LOW
        301-600: MEDIUM
        601-800: HIGH
        801+: CRITICAL
        """
        if risk_score <= 300:
            return RiskLevel.LOW
        elif risk_score <= 600:
            return RiskLevel.MEDIUM
        elif risk_score <= 800:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    @staticmethod
    def calculate_decision(risk_score: int, triggered_rules: List[RiskRule]) -> Decision:
        """Calculate a consultive decision based on risk score and triggered rules"""
        risk_level = DecisionEngineService.calculate_risk_level(risk_score)
        
        # Collect all actions from triggered rules
        actions = set()
        for rule in triggered_rules:
            actions.add(rule.action)
        
        # Priority-based decision logic
        if "BLOCK_ACCOUNT" in actions:
            return Decision.BLOCK_ACCOUNT
        
        if "HOLD_TRANSACTION" in actions or risk_level == RiskLevel.HIGH:
            return Decision.HOLD_TRANSACTION
        
        if "MANUAL_REVIEW" in actions or risk_level == RiskLevel.CRITICAL:
            return Decision.MANUAL_REVIEW
        
        if "STEP_UP" in actions:
            return Decision.STEP_UP
        
        if "MONITOR" in actions or risk_level == RiskLevel.MEDIUM:
            return Decision.MONITOR
        
        if "DENY" in actions:
            return Decision.DENY
        
        # Default to APPROVE for low risk
        return Decision.APPROVE
    
    @staticmethod
    def create_decision(
        db: Session,
        event_id: str,
        risk_score: int,
        triggered_rules: List[RiskRule]
    ) -> RiskDecision:
        """Create a risk decision record"""
        decision_id = str(uuid.uuid4())
        correlation_id = get_correlation_id()
        
        risk_level = DecisionEngineService.calculate_risk_level(risk_score)
        decision = DecisionEngineService.calculate_decision(risk_score, triggered_rules)
        
        # Build reasons and triggered rules list
        triggered_rule_ids = [rule.id for rule in triggered_rules]
        reasons = []
        
        for rule in triggered_rules:
            reasons.append({
                "rule_id": rule.id,
                "rule_name": rule.name,
                "risk_points": rule.risk_points,
                "action": rule.action,
            })
        
        risk_decision = RiskDecision(
            id=decision_id,
            event_id=event_id,
            risk_score=risk_score,
            risk_level=risk_level,
            decision=decision,
            triggered_rules=triggered_rule_ids,
            reasons=reasons,
            correlation_id=correlation_id,
        )
        
        db.add(risk_decision)
        db.commit()
        db.refresh(risk_decision)
        
        logger.info(
            f"Risk decision created",
            extra={
                "decision_id": decision_id,
                "event_id": event_id,
                "risk_score": risk_score,
                "risk_level": risk_level,
                "decision": decision,
                "triggered_rules_count": len(triggered_rule_ids),
                "correlation_id": correlation_id,
            }
        )
        
        return risk_decision
