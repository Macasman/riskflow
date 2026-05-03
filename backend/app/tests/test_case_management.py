import pytest
from app.models.risk_case import RiskCase, CaseStatus

def test_list_cases(client, admin_token, db):
    """Test listing cases"""
    response = client.get(
        "/api/cases/",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "cases" in data
    assert "skip" in data
    assert "limit" in data

def test_list_cases_with_filter(client, admin_token, db):
    """Test listing cases with status filter"""
    response = client.get(
        "/api/cases/?status=OPEN",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "total" in data

def test_list_cases_without_auth(client):
    """Test listing cases without authentication"""
    response = client.get("/api/cases/")
    
    assert response.status_code == 403
