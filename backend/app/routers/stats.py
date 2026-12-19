from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.categorie import Categorie
from app.models.historique_action import HistoriqueAction
from app.models.prediction import Prediction
from app.models.reclamation import Reclamation
from app.security import require_role

router = APIRouter(
    prefix="/stats",
    tags=["stats"],
    dependencies=[Depends(require_role("Agent", "Responsable"))],
)


def _period_query(
    db: Session,
    date_debut: datetime | None,
    date_fin: datetime | None,
):
    if date_debut and date_fin and date_debut > date_fin:
        raise HTTPException(status_code=422, detail="La date de début doit précéder la date de fin.")

    query = db.query(Reclamation)
    if date_debut is not None:
        query = query.filter(Reclamation.date_creation >= date_debut)
    if date_fin is not None:
        query = query.filter(Reclamation.date_creation <= date_fin)
    return query


def _as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def _calculate_stats(
    db: Session,
    date_debut: datetime | None,
    date_fin: datetime | None,
) -> dict[str, Any]:
    claims_query = _period_query(db, date_debut, date_fin)
    claims = claims_query.all()
    claim_ids = [claim.id for claim in claims]

    status_rows = (
        db.query(Reclamation.statut, func.count(Reclamation.id))
        .filter(Reclamation.id.in_(claim_ids))
        .group_by(Reclamation.statut)
        .all()
        if claim_ids
        else []
    )
    category_rows = (
        db.query(Categorie.id, Categorie.code, Categorie.label, func.count(Reclamation.id))
        .join(Reclamation, Reclamation.categorie_validee_id == Categorie.id)
        .filter(Reclamation.id.in_(claim_ids))
        .group_by(Categorie.id, Categorie.code, Categorie.label)
        .order_by(Categorie.code)
        .all()
        if claim_ids
        else []
    )

    latest_predictions = (
        db.query(
            Prediction.reclamation_id.label("reclamation_id"),
            func.max(Prediction.id).label("prediction_id"),
        )
        .filter(Prediction.reclamation_id.in_(claim_ids))
        .group_by(Prediction.reclamation_id)
        .subquery()
    )
    comparison_rows = (
        db.query(Reclamation.categorie_validee_id, Prediction.categorie_proposee_id)
        .join(latest_predictions, latest_predictions.c.reclamation_id == Reclamation.id)
        .join(Prediction, Prediction.id == latest_predictions.c.prediction_id)
        .filter(
            Reclamation.id.in_(claim_ids),
            Reclamation.categorie_validee_id.is_not(None),
        )
        .all()
        if claim_ids
        else []
    )
    corrections = sum(validated_id != proposed_id for validated_id, proposed_id in comparison_rows)

    resolution_rows = (
        db.query(Reclamation.id, Reclamation.date_creation, HistoriqueAction.created_at)
        .join(HistoriqueAction, HistoriqueAction.reclamation_id == Reclamation.id)
        .filter(
            Reclamation.id.in_(claim_ids),
            HistoriqueAction.action == "Changement de statut",
            HistoriqueAction.nouvelle_valeur == "Résolu",
        )
        .order_by(HistoriqueAction.created_at)
        .all()
        if claim_ids
        else []
    )
    resolution_hours: dict[int, float] = {}
    for claim_id, created_at, resolved_at in resolution_rows:
        if claim_id not in resolution_hours:
            resolution_hours[claim_id] = (
                _as_utc(resolved_at) - _as_utc(created_at)
            ).total_seconds() / 3600

    return {
        "periode": {"date_debut": date_debut, "date_fin": date_fin},
        "volume_total": len(claims),
        "repartition_par_statut": [
            {"statut": statut, "total": total} for statut, total in status_rows
        ],
        "repartition_par_categorie_validee": [
            {"categorie_id": category_id, "code": code, "label": label, "total": total}
            for category_id, code, label, total in category_rows
        ],
        "reclamations_corrigees": corrections,
        "reclamations_comparables": len(comparison_rows),
        "taux_correction": corrections / len(comparison_rows) if comparison_rows else None,
        "delai_moyen_resolution_heures": (
            sum(resolution_hours.values()) / len(resolution_hours) if resolution_hours else None
        ),
        "reclamations_a_verifier": sum(claim.statut == "À vérifier" for claim in claims),
    }


@router.get("/dashboard")
def dashboard_stats(
    date_debut: datetime | None = Query(default=None),
    date_fin: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return _calculate_stats(db, date_debut, date_fin)


@router.get("/reclamations")
def reclamations_stats(
    date_debut: datetime | None = Query(default=None),
    date_fin: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return _calculate_stats(db, date_debut, date_fin)
