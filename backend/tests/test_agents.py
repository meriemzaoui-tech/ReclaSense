from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import HistoriqueAction, Reclamation, User
from app.security import create_access_token, verify_password


@pytest.fixture
def agents_context():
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
        with TestClient(app) as client:
            yield client, db
    finally:
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def _headers(role: str = "Responsable") -> dict[str, str]:
    token = create_access_token(subject=f"{role.lower()}@agents.test", role=role)
    return {"Authorization": f"Bearer {token}"}


def _create_agent(client: TestClient, headers: dict[str, str]) -> dict:
    response = client.post(
        "/agents/",
        headers=headers,
        json={
            "email": f"agent.{uuid4().hex}@example.com",
            "full_name": "Agent de test",
            "password": "secure-password",
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        ("get", "/agents/", None),
        ("post", "/agents/", {"email": "new.agent@example.com", "password": "password123"}),
        ("get", "/agents/1", None),
        ("patch", "/agents/1/desactiver", None),
        ("patch", "/agents/1/reactiver", None),
        ("get", "/agents/1/dossiers", None),
    ],
)
def test_agent_management_requires_responsable(
    agents_context, method: str, path: str, payload: dict | None
) -> None:
    client, _ = agents_context
    request = getattr(client, method)
    assert request(path).status_code == 401
    assert request(path, headers=_headers("Client")).status_code == 403
    assert request(path, headers=_headers("Agent")).status_code == 403


def test_create_agent_hashes_password_and_lists_only_safe_fields(agents_context) -> None:
    client, db = agents_context
    headers = _headers()
    payload = {
        "email": f"created.{uuid4().hex}@example.com",
        "full_name": "Agent créé",
        "password": "secure-password",
    }

    created = client.post("/agents/", headers=headers, json=payload)
    listed = client.get("/agents/", headers=headers)

    assert created.status_code == 201
    assert created.json() == {
        "id": created.json()["id"],
        "email": payload["email"],
        "full_name": payload["full_name"],
        "role": "Agent",
        "actif": True,
    }
    assert "password" not in created.text and "password_hash" not in created.text
    record = db.query(User).filter_by(email=payload["email"]).one()
    assert record.password_hash != payload["password"]
    assert verify_password(payload["password"], record.password_hash)
    assert listed.status_code == 200
    assert [agent["email"] for agent in listed.json()] == [payload["email"]]


def test_duplicate_email_and_invalid_payload_are_rejected(agents_context) -> None:
    client, _ = agents_context
    headers = _headers()
    payload = {
        "email": f"duplicate.{uuid4().hex}@example.com",
        "full_name": "Agent",
        "password": "secure-password",
    }

    assert client.post("/agents/", headers=headers, json=payload).status_code == 201
    assert client.post("/agents/", headers=headers, json=payload).status_code == 409
    payload["password"] = "short"
    assert client.post("/agents/", headers=headers, json=payload).status_code == 422


def test_agent_detail_deactivation_reactivation_and_not_found(agents_context) -> None:
    client, db = agents_context
    headers = _headers()
    created = _create_agent(client, headers)
    agent_id = created["id"]

    detail = client.get(f"/agents/{agent_id}", headers=headers)
    deactivated = client.patch(f"/agents/{agent_id}/desactiver", headers=headers)
    reactivated = client.patch(f"/agents/{agent_id}/reactiver", headers=headers)

    assert detail.status_code == 200 and detail.json()["actif"] is True
    assert deactivated.status_code == 200 and deactivated.json()["actif"] is False
    assert reactivated.status_code == 200 and reactivated.json()["actif"] is True
    assert db.query(User).filter_by(id=agent_id).one().actif is True
    assert client.get("/agents/9999", headers=headers).status_code == 404
    assert client.patch("/agents/9999/desactiver", headers=headers).status_code == 404
    assert client.patch("/agents/9999/reactiver", headers=headers).status_code == 404


def test_agent_dossiers_are_derived_from_action_history(agents_context) -> None:
    client, db = agents_context
    headers = _headers()
    agent = _create_agent(client, headers)
    claim = Reclamation(
        reference_unique=f"REC-{uuid4().hex}",
        texte="Réclamation liée à cet agent.",
        statut="En cours",
    )
    db.add(claim)
    db.flush()
    db.add(
        HistoriqueAction(
            reclamation_id=claim.id,
            agent_id=agent["id"],
            action="Changement de statut",
            nouvelle_valeur="En cours",
        )
    )
    db.commit()

    response = client.get(f"/agents/{agent['id']}/dossiers", headers=headers)

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [claim.id]
    assert client.get("/agents/9999/dossiers", headers=headers).status_code == 404


def test_inactive_agent_cannot_log_in(agents_context) -> None:
    client, _ = agents_context
    agent = _create_agent(client, _headers())
    response = client.patch(f"/agents/{agent['id']}/desactiver", headers=_headers())

    assert response.status_code == 200
    login = client.post(
        "/auth/login",
        json={"email": agent["email"], "password": "secure-password"},
    )
    assert login.status_code == 401
