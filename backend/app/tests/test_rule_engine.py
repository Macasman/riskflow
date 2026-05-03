import pytest
from app.models.risk_rule import RiskRule
from app.services.rule_engine_service import RuleEngineService

def test_evaluate_rule_equals(db):
    """Test rule evaluation with EQUALS operator"""
    rule = RiskRule(
        id="rule1",
        name="Test Rule",
        event_type="PIX_OUT",
        condition_field="event_type",
        operator="EQUALS",
        condition_value="PIX_OUT",
        risk_points=100,
        action="MONITOR",
        is_active=True,
    )
    db.add(rule)
    db.commit()
    
    assert RuleEngineService.evaluate_condition("PIX_OUT", "EQUALS", "PIX_OUT") == True
    assert RuleEngineService.evaluate_condition("PIX_IN", "EQUALS", "PIX_OUT") == False

def test_evaluate_rule_greater_than(db):
    """Test rule evaluation with GREATER_THAN operator"""
    assert RuleEngineService.evaluate_condition(5000, "GREATER_THAN", "3000") == True
    assert RuleEngineService.evaluate_condition(2000, "GREATER_THAN", "3000") == False

def test_evaluate_rule_contains(db):
    """Test rule evaluation with CONTAINS operator"""
    assert RuleEngineService.evaluate_condition("Mozilla/5.0", "CONTAINS", "Mozilla") == True
    assert RuleEngineService.evaluate_condition("Chrome", "CONTAINS", "Mozilla") == False
