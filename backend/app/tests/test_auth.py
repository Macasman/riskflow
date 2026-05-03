import pytest

def test_login_success(client, db, admin_user):
    """Test successful login"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@test.com",
            "password": "testpass123",
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "admin@test.com"
    assert data["user"]["role"] == "ADMIN"

def test_login_invalid_credentials(client, db):
    """Test login with invalid credentials"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "nonexistent@test.com",
            "password": "wrongpassword",
        }
    )
    
    assert response.status_code == 401

def test_get_current_user(client, admin_token):
    """Test getting current user info"""
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "admin@test.com"
    assert data["role"] == "ADMIN"

def test_unauthorized_request(client):
    """Test request without authentication"""
    response = client.get("/api/auth/me")
    
    assert response.status_code == 403
