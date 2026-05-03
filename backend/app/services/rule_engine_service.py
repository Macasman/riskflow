import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Tuple
from ..models.risk_rule import RiskRule, RuleOperator
from ..models.risk_event import RiskEvent

logger = logging.getLogger(__name__)

class RuleEngineService:
    @staticmethod
    def get_active_rules(db: Session, event_type: str) -> List[RiskRule]:
        """Get all active rules for a specific event type"""
        return db.query(RiskRule).filter(
            and_(
                RiskRule.event_type == event_type,
                RiskRule.is_active == True
            )
        ).all()
    
    @staticmethod
    def evaluate_condition(value: any, operator: str, condition_value: str) -> bool:
        """Evaluate a single condition"""
        try:
            if operator == RuleOperator.EQUALS or operator == "EQUALS":
                if isinstance(value, bool) or str(value).lower() in ["true", "false"]:
                    return str(value).lower() == str(condition_value).lower()
                return str(value) == str(condition_value)
            elif operator == RuleOperator.NOT_EQUALS or operator == "NOT_EQUALS":
                if isinstance(value, bool) or str(value).lower() in ["true", "false"]:
                    return str(value).lower() != str(condition_value).lower()
                return str(value) != str(condition_value)
            elif operator == RuleOperator.GREATER_THAN or operator == "GREATER_THAN":
                return float(value) > float(condition_value)
            elif operator == RuleOperator.LESS_THAN or operator == "LESS_THAN":
                return float(value) < float(condition_value)
            elif operator == RuleOperator.GREATER_THAN_OR_EQUAL or operator == "GREATER_THAN_OR_EQUAL":
                return float(value) >= float(condition_value)
            elif operator == RuleOperator.LESS_THAN_OR_EQUAL or operator == "LESS_THAN_OR_EQUAL":
                return float(value) <= float(condition_value)
            elif operator == RuleOperator.CONTAINS or operator == "CONTAINS":
                return str(condition_value).lower() in str(value).lower()
            return False
        except Exception as e:
            logger.error(f"Error evaluating condition: {str(e)}")
            return False
    
    @staticmethod
    def get_field_value(event: RiskEvent, field_name: str) -> any:
        """Extract field value from event, including nested metadata paths."""
        # Support dotted path notation
        if '.' in field_name:
            current = event
            for part in field_name.split('.'):
                if current is None:
                    return None
                if hasattr(current, part):
                    current = getattr(current, part)
                elif isinstance(current, dict) and part in current:
                    current = current[part]
                else:
                    return None
            return current

        # Direct event attributes
        if hasattr(event, field_name):
            return getattr(event, field_name)
        
        # Metadata fields
        if getattr(event, 'event_metadata', None) and isinstance(event.event_metadata, dict):
            return event.event_metadata.get(field_name)
        
        return None
    
    @staticmethod
    def evaluate_rules(db: Session, event: RiskEvent) -> Tuple[List[RiskRule], int]:
        """Evaluate all active rules for an event
        
        Returns:
            Tuple of (triggered_rules, total_risk_points)
        """
        rules = RuleEngineService.get_active_rules(db, event.event_type)
        triggered_rules = []
        total_risk_points = 0
        
        for rule in rules:
            # If rule has no condition, always trigger
            if not rule.condition_field or not rule.operator:
                triggered_rules.append(rule)
                total_risk_points += rule.risk_points
                logger.debug(f"Rule {rule.id} triggered (no condition)")
                continue
            
            # Evaluate condition
            field_value = RuleEngineService.get_field_value(event, rule.condition_field)
            
            if field_value is None:
                continue
            
            if RuleEngineService.evaluate_condition(field_value, rule.operator, rule.condition_value):
                triggered_rules.append(rule)
                total_risk_points += rule.risk_points
                logger.debug(
                    f"Rule {rule.id} triggered",
                    extra={
                        "field": rule.condition_field,
                        "value": field_value,
                        "operator": rule.operator,
                        "condition_value": rule.condition_value,
                    }
                )
        
        return triggered_rules, total_risk_points
