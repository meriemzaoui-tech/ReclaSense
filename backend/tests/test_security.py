import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app
from app.security import create_access_token
from jose import jwt

client = TestClient(app)


@pytest.mark.parametrize("path", ["/agents/", "/stats/dashboard", "/stats/reclamations"])
def test_agent_and_responsable_can_access_protected_routes(path: str) -> None:
    for role in ("Agent", "Responsable"):
        token = create_access_token(subject=f"{role.lower()}@example.test", role=role)
        response = client.get(path, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200


@pytest.mark.parametrize("path", ["/agents/", "/stats/dashboard", "/stats/reclamations"])
def test_protected_routes_require_authentication(path: str) -> None:
    assert client.get(path).status_code == 401


@pytest.mark.parametrize("path", ["/agents/", "/stats/dashboard", "/stats/reclamations"])
def test_client_role_cannot_access_protected_routes(path: str) -> None:
    token = create_access_token(subject="client@example.test", role="Client")
    response = client.get(path, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_token_without_role_cannot_access_protected_routes() -> None:
    token = jwt.encode({"sub": "legacy@example.test"}, get_settings().jwt_secret, algorithm="HS256")
    response = client.get("/agents/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403
