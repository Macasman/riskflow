import pytest
import json

def test_ingest_event(client, admin_token, db):
    """Test event ingestion"""
    event_payload = {
        "event_type": "PIX_OUT",
        "account_id": "12345",
        "customer_document": "00000000000",
        "amount": 4500.00,
        "destination_document": "11111111111",
        "device_id": "device-abc",
        "ip_address": "189.10.10.10",
        "user_agent": "Mozilla/5.0",
        "metadata": {
            "account_age_days": 3,
            "new_device": True,
            "first_transaction_to_recipient": True
        }
    }
    
    response = client.post(
        "/api/events/ingest",
        json=event_payload,
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "event_id" in data
    assert "risk_score" in data
    assert "risk_level" in data
    assert "decision" in data
    assert "correlation_id" in data

def test_ingest_event_without_auth(client):
    """Test event ingestion without authentication"""
    event_payload = {
        "event_type": "PIX_OUT",
        "account_id": "12345",
        "customer_document": "00000000000",
        "amount": 4500.00,
    }
    
    response = client.post(
        "/api/events/ingest",
        json=event_payload,
    )
    
    assert response.status_code == 403
