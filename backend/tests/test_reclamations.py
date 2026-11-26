from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_list_reclamations_route() -> None:
    response = client.get("/reclamations/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_get_reclamation_route() -> None:
    response = client.get("/reclamations/42")
    assert response.status_code == 200
