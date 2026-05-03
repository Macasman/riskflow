import pytest
from app.services.decision_engine_service import DecisionEngineService
from app.models.risk_decision import RiskLevel

def test_calculate_risk_level_low():
    """Test risk level calculation - LOW"""
    level = DecisionEngineService.calculate_risk_level(250)
    assert level == RiskLevel.LOW

def test_calculate_risk_level_medium():
    """Test risk level calculation - MEDIUM"""
    level = DecisionEngineService.calculate_risk_level(450)
    assert level == RiskLevel.MEDIUM

def test_calculate_risk_level_high():
    """Test risk level calculation - HIGH"""
    level = DecisionEngineService.calculate_risk_level(700)
    assert level == RiskLevel.HIGH

def test_calculate_risk_level_critical():
    """Test risk level calculation - CRITICAL"""
    level = DecisionEngineService.calculate_risk_level(850)
    assert level == RiskLevel.CRITICAL
