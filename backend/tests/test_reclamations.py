import re
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Categorie, HistoriqueAction, Note, Prediction, Reclamation, Service, User
from app.services.classification_service import PredictionResult
from app.security import create_access_token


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
def client(test_db, monkeypatch):
    class MissingClassifier:
        def predict(self, text):
            raise FileNotFoundError("test model missing")

    monkeypatch.setattr("app.routers.reclamations.get_classifieur", lambda: MissingClassifier())
    def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_db, None)


def _auth_headers(test_db, role: str = "Agent") -> dict[str, str]:
    email = f"{role.lower()}@internal.test"
    if test_db.query(User).filter_by(email=email).first() is None:
        test_db.add(User(email=email, password_hash="test-hash", role=role))
        test_db.commit()
    token = create_access_token(subject=email, role=role)
    return {"Authorization": f"Bearer {token}"}


def _create_claim(client: TestClient, texte: str = "Réclamation de test valide.") -> str:
    response = client.post("/reclamations/", json={"texte": texte})
    assert response.status_code == 201
    return response.json()["reference_suivi"]


def _create_category(test_db, code: str, service_name: str | None) -> Categorie:
    service = None
    if service_name is not None:
        service = test_db.query(Service).filter_by(name=service_name).first()
        if service is None:
            service = Service(name=service_name)
            test_db.add(service)
            test_db.flush()
    category = Categorie(
        code=code,
        label=code,
        service_id=service.id if service else None,
    )
    test_db.add(category)
    test_db.commit()
    return category


@pytest.mark.parametrize("role", ["Agent", "Responsable"])
def test_agent_roles_can_access_reclamation_list(client: TestClient, test_db, role: str) -> None:
    response = client.get("/reclamations/", headers=_auth_headers(test_db, role))
    assert response.status_code == 200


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
    assert reclamation.statut == "\u00c0 v\u00e9rifier"
    actions = test_db.query(HistoriqueAction).filter_by(reclamation_id=reclamation.id).all()
    assert [action.nouvelle_valeur for action in actions] == ["Nouveau", "\u00c0 v\u00e9rifier"]
    assert test_db.query(Prediction).filter_by(reclamation_id=reclamation.id).count() == 0


@pytest.mark.parametrize(("score", "expected_status"), [(0.91, "Nouveau"), (0.42, "\u00c0 v\u00e9rifier")])
def test_deposit_records_prediction_and_applies_confidence_threshold(
    client: TestClient, test_db, monkeypatch, score: float, expected_status: str
) -> None:
    category = _create_category(test_db, "C1", "Facturation")

    class SimulatedClassifier:
        def predict(self, text: str) -> PredictionResult:
            return PredictionResult("C1", score, "test-v1")

    monkeypatch.setattr(
        "app.routers.reclamations.get_classifieur", lambda: SimulatedClassifier()
    )
    response = client.post("/reclamations/", json={"texte": "Remboursement demande."})

    assert response.status_code == 201
    claim = test_db.query(Reclamation).filter_by(
        reference_unique=response.json()["reference_suivi"]
    ).one()
    prediction = test_db.query(Prediction).filter_by(reclamation_id=claim.id).one()
    assert (prediction.categorie_proposee_id, prediction.score_confiance, prediction.version_modele) == (
        category.id, score, "test-v1"
    )
    assert claim.statut == expected_status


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


@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        ("get", "/reclamations/", None),
        ("get", "/reclamations/gestion/1", None),
        ("put", "/reclamations/gestion/1/categorie", {"categorie_id": 1}),
        ("put", "/reclamations/gestion/1/statut", {"statut": "En cours"}),
        ("post", "/reclamations/gestion/1/notes", {"content": "Note"}),
        ("post", "/reclamations/gestion/1/archiver", None),
    ],
)
@pytest.mark.parametrize("role", [None, "Client"])
def test_agent_routes_reject_missing_or_client_role(
    client: TestClient, role: str | None, method: str, path: str, payload: dict | None
) -> None:
    headers = {}
    if role is not None:
        headers = {"Authorization": f"Bearer {create_access_token('client@test.local', role=role)}"}
    request_kwargs = {"headers": headers}
    if payload is not None:
        request_kwargs["json"] = payload
    response = client.request(method.upper(), path, **request_kwargs)
    if role is None:
        assert response.status_code in {401, 403}
    else:
        assert response.status_code == 403


def test_category_validation_and_correction_are_audited(client: TestClient, test_db) -> None:
    reference = _create_claim(client)
    reclamation = test_db.query(Reclamation).filter_by(reference_unique=reference).one()
    first_category = _create_category(test_db, "C1", "Facturation")
    second_category = _create_category(test_db, "C2", "Logistique")
    headers = _auth_headers(test_db)

    first = client.put(
        f"/reclamations/gestion/{reclamation.id}/categorie",
        json={"categorie_id": first_category.id},
        headers=headers,
    )
    corrected = client.put(
        f"/reclamations/gestion/{reclamation.id}/categorie",
        json={"categorie_id": second_category.id},
        headers=headers,
    )

    assert first.status_code == corrected.status_code == 200
    assert first.json()["service"]["name"] == "Facturation"
    assert corrected.json()["categorie_validee"]["code"] == "C2"
    assert corrected.json()["service"]["name"] == "Logistique"
    category_changes = (
        test_db.query(HistoriqueAction)
        .filter_by(reclamation_id=reclamation.id, action="Validation ou correction de catégorie")
        .order_by(HistoriqueAction.id)
        .all()
    )
    assert [(entry.ancienne_valeur, entry.nouvelle_valeur) for entry in category_changes] == [
        (None, "C1"),
        ("C1", "C2"),
    ]
    service_changes = (
        test_db.query(HistoriqueAction)
        .filter_by(reclamation_id=reclamation.id, action="Affectation au service")
        .order_by(HistoriqueAction.id)
        .all()
    )
    assert [(entry.ancienne_valeur, entry.nouvelle_valeur) for entry in service_changes] == [
        (None, "Facturation"),
        ("Facturation", "Logistique"),
    ]


def test_validating_c6_keeps_claim_in_manual_review(client: TestClient, test_db) -> None:
    reference = _create_claim(client)
    reclamation = test_db.query(Reclamation).filter_by(reference_unique=reference).one()
    category = _create_category(test_db, "C6", None)

    response = client.put(
        f"/reclamations/gestion/{reclamation.id}/categorie",
        json={"categorie_id": category.id},
        headers=_auth_headers(test_db),
    )

    assert response.status_code == 200
    assert response.json()["service"] is None
    assert response.json()["statut"] == "À vérifier"
    assert test_db.query(Reclamation).filter_by(id=reclamation.id).one().statut == "À vérifier"


def test_agent_list_filters_paginates_and_excludes_archived(client: TestClient, test_db) -> None:
    references = [_create_claim(client, f"Réclamation numéro {number}.") for number in range(3)]
    category = _create_category(test_db, "C1", "Facturation")
    records = [test_db.query(Reclamation).filter_by(reference_unique=ref).one() for ref in references]
    records[0].statut = "En cours"
    records[0].categorie_validee_id = category.id
    records[1].statut = "À vérifier"
    records[2].archivee = True
    test_db.commit()
    headers = _auth_headers(test_db)

    filtered = client.get(
        "/reclamations/",
        params={
            "statut": "En cours",
            "categorie_validee_id": category.id,
            "date_debut": (records[0].date_creation - timedelta(days=1)).isoformat(),
            "date_fin": (records[0].date_creation + timedelta(days=1)).isoformat(),
            "reference": references[0][-6:],
            "limit": 10,
        },
        headers=headers,
    )
    all_active = client.get("/reclamations/", headers=headers)
    first_page = client.get("/reclamations/?limit=1&skip=0", headers=headers)
    second_page = client.get("/reclamations/?limit=1&skip=1", headers=headers)

    assert filtered.status_code == 200
    assert [item["reference_unique"] for item in filtered.json()["items"]] == [references[0]]
    assert all_active.json()["total"] == 2
    assert references[2] not in {item["reference_unique"] for item in all_active.json()["items"]}
    assert first_page.json()["total"] == 2
    assert first_page.json()["items"][0]["reference_unique"] != second_page.json()["items"][0]["reference_unique"]


@pytest.mark.parametrize("target_status", ["Résolu", "Clôturé"])
def test_forbidden_status_transitions_are_rejected(
    client: TestClient, test_db, target_status: str
) -> None:
    reference = _create_claim(client)
    reclamation = test_db.query(Reclamation).filter_by(reference_unique=reference).one()
    response = client.put(
        f"/reclamations/gestion/{reclamation.id}/statut",
        json={"statut": target_status},
        headers=_auth_headers(test_db),
    )

    assert response.status_code == 409


def test_cannot_start_processing_before_category_has_service(client: TestClient, test_db) -> None:
    reference = _create_claim(client)
    reclamation = test_db.query(Reclamation).filter_by(reference_unique=reference).one()
    response = client.put(
        f"/reclamations/gestion/{reclamation.id}/statut",
        json={"statut": "En cours"},
        headers=_auth_headers(test_db),
    )

    assert response.status_code == 409
    assert test_db.query(Reclamation).filter_by(id=reclamation.id).one().statut == "\u00c0 v\u00e9rifier"


def test_status_changes_are_audited(client: TestClient, test_db) -> None:
    reference = _create_claim(client)
    reclamation = test_db.query(Reclamation).filter_by(reference_unique=reference).one()
    category = _create_category(test_db, "C1", "Facturation")
    headers = _auth_headers(test_db)
    client.put(
        f"/reclamations/gestion/{reclamation.id}/categorie",
        json={"categorie_id": category.id},
        headers=headers,
    )

    response = client.put(
        f"/reclamations/gestion/{reclamation.id}/statut",
        json={"statut": "En cours"},
        headers=headers,
    )
    history = (
        test_db.query(HistoriqueAction)
        .filter_by(reclamation_id=reclamation.id, action="Changement de statut")
        .order_by(HistoriqueAction.id)
        .all()
    )

    assert response.status_code == 200
    assert (history[-1].ancienne_valeur, history[-1].nouvelle_valeur) == ("\u00c0 v\u00e9rifier", "En cours")


def test_internal_detail_notes_and_logical_archiving(client: TestClient, test_db) -> None:
    reference = _create_claim(client)
    reclamation = test_db.query(Reclamation).filter_by(reference_unique=reference).one()
    headers = _auth_headers(test_db)
    added = client.post(
        f"/reclamations/gestion/{reclamation.id}/notes",
        json={"content": "Note réservée au traitement interne."},
        headers=headers,
    )
    detail = client.get(f"/reclamations/gestion/{reclamation.id}", headers=headers)
    archived = client.post(f"/reclamations/gestion/{reclamation.id}/archiver", headers=headers)

    assert added.status_code == 201
    assert detail.status_code == 200
    assert detail.json()["texte"] == "Réclamation de test valide."
    assert detail.json()["notes"][0]["content"] == "Note réservée au traitement interne."
    assert archived.json() == {"archivee": True}
    assert test_db.query(Reclamation).filter_by(id=reclamation.id).one() is not None
    assert test_db.query(HistoriqueAction).filter_by(
        reclamation_id=reclamation.id, action="Archivage de la réclamation"
    ).count() == 1
