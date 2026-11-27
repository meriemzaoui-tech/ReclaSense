from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models.user import User
from app.security import decode_access_token, hash_password

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_login_valid_credentials() -> None:
    email = f"test.login.{uuid4().hex}@reclasense.test"
    db = SessionLocal()
    user = User(
        email=email,
        password_hash=hash_password("test-password"),
        role="Responsable",
        full_name="Test Login",
    )
    db.add(user)
    db.commit()
    try:
        response = client.post(
            "/auth/login",
            json={"email": email, "password": "test-password"},
        )
        assert response.status_code == 200
        assert "access_token" in response.json()
        assert decode_access_token(response.json()["access_token"])["role"] == "Responsable"
        assert response.json()["token_type"] == "bearer"
    finally:
        db.delete(user)
        db.commit()
        db.close()


def test_login_invalid_credentials() -> None:
    response = client.post(
        "/auth/login",
        json={"email": "admin@reclasense.local", "password": "wrong-password"},
    )
    assert response.status_code == 401
    assert "detail" in response.json()
