from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Categorie, HistoriqueAction, Prediction, Reclamation
from app.security import create_access_token


STATS_PATHS = ("/stats/dashboard", "/stats/reclamations")


@pytest.fixture
def stats_context():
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
    with TestClient(app) as client:
        yield client, db
    app.dependency_overrides.pop(get_db, None)
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def _headers(role: str = "Agent") -> dict[str, str]:
    token = create_access_token(subject=f"{role.lower()}@stats.test", role=role)
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.parametrize("path", STATS_PATHS)
def test_stats_routes_require_agent_or_responsable(stats_context, path: str) -> None:
    client, _ = stats_context
    assert client.get(path).status_code == 401
    assert client.get(path, headers=_headers("Client")).status_code == 403
    assert client.get(path, headers=_headers("Responsable")).status_code == 200


@pytest.mark.parametrize("path", STATS_PATHS)
def test_stats_report_validated_categories_corrections_resolution_and_period(
    stats_context, path: str
) -> None:
    client, db = stats_context
    proposed = Categorie(code="C1", label="Paiement")
    validated = Categorie(code="C2", label="Livraison")
    db.add_all([proposed, validated])
    db.flush()
    resolved = Reclamation(
        reference_unique="REC-1",
        texte="Réclamation résolue.",
        statut="Résolu",
        categorie_validee_id=validated.id,
    )
    pending = Reclamation(
        reference_unique="REC-2",
        texte="Réclamation à vérifier.",
        statut="À vérifier",
    )
    db.add_all([resolved, pending])
    db.flush()
    resolved.date_creation = resolved.date_creation - timedelta(hours=4)
    db.add_all(
        [
            Prediction(
                reclamation_id=resolved.id,
                categorie_proposee_id=proposed.id,
                score_confiance=0.8,
                version_modele="test",
            ),
            HistoriqueAction(
                reclamation_id=resolved.id,
                action="Changement de statut",
                nouvelle_valeur="Résolu",
            ),
        ]
    )
    db.commit()
    history = db.query(HistoriqueAction).filter_by(reclamation_id=resolved.id).one()
    history.created_at = resolved.date_creation + timedelta(hours=4)
    db.commit()

    response = client.get(path, headers=_headers(), params={"date_debut": (resolved.date_creation - timedelta(days=1)).isoformat()})

    assert response.status_code == 200
    data = response.json()
    assert data["volume_total"] == 2
    assert data["repartition_par_categorie_validee"] == [
        {"categorie_id": validated.id, "code": "C2", "label": "Livraison", "total": 1}
    ]
    assert data["reclamations_corrigees"] == 1
    assert data["reclamations_comparables"] == 1
    assert data["taux_correction"] == 1.0
    assert data["delai_moyen_resolution_heures"] == 4.0
    assert data["reclamations_a_verifier"] == 1
    assert {item["statut"]: item["total"] for item in data["repartition_par_statut"]} == {
        "Résolu": 1,
        "À vérifier": 1,
    }


@pytest.mark.parametrize("path", STATS_PATHS)
def test_stats_reject_reversed_period(stats_context, path: str) -> None:
    client, _ = stats_context
    response = client.get(
        path,
        headers=_headers(),
        params={
            "date_debut": "2026-12-02T00:00:00+00:00",
            "date_fin": "2026-12-01T00:00:00+00:00",
        },
    )

    assert response.status_code == 422
