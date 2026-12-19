import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import get_settings
from app.database import Base, get_db
from app.main import app
from app.security import create_access_token
from jose import jwt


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
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.mark.parametrize("path", ["/agents/", "/stats/dashboard", "/stats/reclamations"])
def test_role_access_matches_protected_routes(client: TestClient, path: str) -> None:
    if path.startswith("/agents/"):
        token = create_access_token(subject="agent@example.test", role="Agent")
        response = client.get(path, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 403
    allowed_roles = ("Responsable",) if path.startswith("/agents/") else ("Agent", "Responsable")
    for role in allowed_roles:
        token = create_access_token(subject=f"{role.lower()}@example.test", role=role)
        response = client.get(path, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200


@pytest.mark.parametrize("path", ["/agents/", "/stats/dashboard", "/stats/reclamations"])
def test_protected_routes_require_authentication(client: TestClient, path: str) -> None:
    assert client.get(path).status_code == 401


@pytest.mark.parametrize("path", ["/agents/", "/stats/dashboard", "/stats/reclamations"])
def test_client_role_cannot_access_protected_routes(client: TestClient, path: str) -> None:
    token = create_access_token(subject="client@example.test", role="Client")
    response = client.get(path, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_token_without_role_cannot_access_protected_routes(client: TestClient) -> None:
    token = jwt.encode({"sub": "legacy@example.test"}, get_settings().jwt_secret, algorithm="HS256")
    response = client.get("/agents/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403
