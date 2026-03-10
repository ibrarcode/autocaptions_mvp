import pytest
import uuid
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.main import app
from app.db.database import SessionLocal, create_all_tables
from app.models.models import User
from app.core.security import hash_password

client = TestClient(app)


@pytest.fixture(scope="module")
def setup_db():
    """Setup test database."""
    create_all_tables()
    yield
    # Cleanup
    from app.db.database import drop_all_tables
    drop_all_tables()


@pytest.fixture
def test_user():
    """Create a test user with unique email and username."""
    db = SessionLocal()
    email = f"test_{uuid.uuid4().hex}@example.com"
    username = f"user_{uuid.uuid4().hex[:6]}"
    user = User(
        username=username,
        email=email,
        hashed_password=hash_password("testpassword"),
        first_name="Test",
        last_name="User"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    db.close()


@pytest.fixture
def auth_token(test_user):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": test_user.email,
            "password": "testpassword"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


class TestAuthIntegration:
    """Integration tests for authentication endpoints."""

    def test_register_user(self):
        unique_email = f"newuser_{uuid.uuid4().hex[:6]}@example.com"
        unique_username = f"newuser_{uuid.uuid4().hex[:6]}"

        response = client.post(
            "/api/v1/auth/register",
            json={
                "username": unique_username,
                "email": unique_email,
                "password": "SecurePassword123",
                "first_name": "New",
                "last_name": "User"
            }
        )

        assert response.status_code == 201
        assert response.json()["username"].startswith("newuser_")

    def test_login_user(self, test_user):
        """Test user login."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "testpassword"
            }
        )
        assert response.status_code == 200
        assert "access_token" in response.json()
        assert "refresh_token" in response.json()

    def test_get_current_user(self, auth_token, test_user):
        """Test getting current user profile."""
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        assert response.json()["username"] == test_user.username


class TestHealthCheck:
    """Integration tests for health check endpoint."""

    def test_health_check(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "OK"
        assert "database" in response.json()
        assert "whisper_model" in response.json()