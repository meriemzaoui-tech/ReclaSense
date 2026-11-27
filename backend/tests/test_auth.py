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
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == "admin@reclasense.local").first()
        if user is None:
            db.add(
                User(
                    email="admin@reclasense.local",
                    password_hash=hash_password("secret123"),
                    role="Responsable",
                    full_name="Admin",
                )
            )
            db.commit()
    finally:
        db.close()

    response = client.post(
        "/auth/login",
        json={"email": "admin@reclasense.local", "password": "secret123"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert decode_access_token(response.json()["access_token"])["role"] == "Responsable"
    assert response.json()["token_type"] == "bearer"


def test_login_invalid_credentials() -> None:
    response = client.post(
        "/auth/login",
        json={"email": "admin@reclasense.local", "password": "wrong-password"},
    )
    assert response.status_code == 401
    assert "detail" in response.json()
