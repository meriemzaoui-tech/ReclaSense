import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.security import decode_access_token, hash_password


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = session_factory()

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client, db
    finally:
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_health_check(client) -> None:
    test_client, _ = client
    response = test_client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_login_valid_credentials(client) -> None:
    test_client, db = client
    email = "test.login@example.com"
    user = User(
        email=email,
        password_hash=hash_password("test-password"),
        role="Responsable",
        full_name="Test Login",
        actif=True,
    )
    db.add(user)
    db.commit()
    response = test_client.post(
        "/auth/login",
        json={"email": email, "password": "test-password"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert decode_access_token(response.json()["access_token"])["role"] == "Responsable"
    assert response.json()["token_type"] == "bearer"


def test_login_invalid_credentials(client) -> None:
    test_client, _ = client
    response = test_client.post(
        "/auth/login",
        json={"email": "unknown@example.com", "password": "wrong-password"},
    )
    assert response.status_code == 401
    assert "detail" in response.json()
