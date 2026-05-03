import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.main import app
from app.core.database import Base, get_db
from app.models.user import User, UserRole
from app.services.auth_service import AuthService

# Test database
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def db():
    """Database fixture for tests"""
    Base.metadata.create_all(bind=engine)
    yield TestingSessionLocal()
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db):
    """Test client fixture"""
    return TestClient(app)

@pytest.fixture(scope="function")
def admin_user(db):
    """Create admin user for testing"""
    user = AuthService.create_user(
        db,
        email="admin@test.com",
        password="testpass123",
        full_name="Admin User",
        role=UserRole.ADMIN,
    )
    return user

@pytest.fixture(scope="function")
def admin_token(client, admin_user):
    """Get admin authentication token"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@test.com",
            "password": "testpass123",
        }
    )
    return response.json()["access_token"]
