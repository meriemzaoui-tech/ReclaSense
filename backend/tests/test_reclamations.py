import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Categorie, HistoriqueAction, Note, Prediction, Reclamation, User


@pytest.fixture
def test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = test_session()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def client(test_db):
    def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_db, None)


def test_list_reclamations_route(client: TestClient) -> None:
    response = client.get("/reclamations/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_valid_deposit_creates_anonymous_claim_and_history(client: TestClient, test_db) -> None:
    response = client.post(
        "/reclamations/",
        json={"texte": "Je souhaite signaler un problème avec ma commande."},
    )

    assert response.status_code == 201
    reference = response.json()["reference_suivi"]
    assert re.fullmatch(r"REC-\d{8}-[A-F0-9]{6}", reference)
    reclamation = test_db.query(Reclamation).filter_by(reference_unique=reference).one()
    assert reclamation.client_id is None
    assert reclamation.statut == "Nouveau"
    action = test_db.query(HistoriqueAction).filter_by(reclamation_id=reclamation.id).one()
    assert action.nouvelle_valeur == "Nouveau"


@pytest.mark.parametrize("texte", ["", "   "])
def test_empty_or_blank_text_is_rejected(client: TestClient, texte: str) -> None:
    response = client.post("/reclamations/", json={"texte": texte})
    assert response.status_code == 422


def test_tracking_references_are_unique(client: TestClient) -> None:
    payload = {"texte": "Le colis reçu ne correspond pas à ma commande."}
    first = client.post("/reclamations/", json=payload)
    second = client.post("/reclamations/", json=payload)

    assert first.status_code == second.status_code == 201
    assert first.json()["reference_suivi"] != second.json()["reference_suivi"]


def test_tracking_returns_status_date_and_validated_category(
    client: TestClient, test_db
) -> None:
    created = client.post(
        "/reclamations/",
        json={"texte": "Je demande le remboursement de ma commande."},
    )
    reference = created.json()["reference_suivi"]
    category = Categorie(code="C1", label="Paiement et facturation")
    test_db.add(category)
    test_db.commit()
    reclamation = test_db.query(Reclamation).filter_by(reference_unique=reference).one()
    reclamation.statut = "En cours"
    reclamation.categorie_validee_id = category.id
    test_db.commit()

    response = client.get(f"/reclamations/{reference}")

    assert response.status_code == 200
    assert response.json() == {
        "statut": "En cours",
        "date_creation": reclamation.date_creation.isoformat(),
        "categorie_validee": {"code": "C1", "label": "Paiement et facturation"},
    }


def test_unknown_tracking_reference_returns_empty_404(client: TestClient) -> None:
    response = client.get("/reclamations/REC-20990101-ABC123")

    assert response.status_code == 404
    assert response.content == b""


def test_tracking_does_not_expose_internal_data(client: TestClient, test_db) -> None:
    user = User(email="private.agent@test.local", password_hash="hash", role="Agent")
    category = Categorie(code="C2", label="Logistique")
    test_db.add_all([user, category])
    test_db.commit()
    created = client.post(
        "/reclamations/",
        json={
            "texte": "INTERNAL CLAIM TEXT THAT MUST NOT BE RETURNED",
            "reference_commande": "PRIVATE-ORDER-987",
        },
    )
    reference = created.json()["reference_suivi"]
    reclamation = test_db.query(Reclamation).filter_by(reference_unique=reference).one()
    reclamation.categorie_validee_id = category.id
    test_db.add_all(
        [
            Prediction(
                reclamation_id=reclamation.id,
                categorie_proposee_id=category.id,
                score_confiance=0.99,
                version_modele="internal-model-v9",
            ),
            Note(
                reclamation_id=reclamation.id,
                author_id=user.id,
                content="PRIVATE INTERNAL NOTE",
            ),
            HistoriqueAction(
                reclamation_id=reclamation.id,
                agent_id=user.id,
                action="PRIVATE INTERNAL ACTION",
            ),
        ]
    )
    test_db.commit()

    response = client.get(f"/reclamations/{reference}")
    body = response.json()

    assert response.status_code == 200
    assert set(body) == {"statut", "date_creation", "categorie_validee"}
    serialized = response.text
    for private_value in (
        "INTERNAL CLAIM TEXT",
        "PRIVATE-ORDER-987",
        "PRIVATE INTERNAL NOTE",
        "PRIVATE INTERNAL ACTION",
        "internal-model-v9",
        "private.agent@test.local",
    ):
        assert private_value not in serialized
