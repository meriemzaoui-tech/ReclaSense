from datetime import datetime
import logging
import secrets
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models.categorie import Categorie
from app.models.historique_action import HistoriqueAction
from app.models.note import Note
from app.models.prediction import Prediction
from app.models.reclamation import Reclamation
from app.models.service import Service
from app.models.user import User
from app.schemas.reclamation import (
    CategorieValidationRequest,
    NoteInternalCreate,
    ReclamationCreate,
    StatutUpdateRequest,
)
from app.security import require_role
from app.services.classification_service import get_classifieur

router = APIRouter(prefix="/reclamations", tags=["reclamations"])
logger = logging.getLogger(__name__)


@router.get("/")
def list_reclamations(
    statut: Literal["Nouveau", "À vérifier", "En cours", "Résolu", "Clôturé"] | None = None,
    categorie_validee_id: int | None = Query(default=None, gt=0),
    date_debut: datetime | None = None,
    date_fin: datetime | None = None,
    reference: str | None = Query(default=None, min_length=1, max_length=100),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _current_user: dict[str, Any] = Depends(require_role("Agent", "Responsable")),
) -> dict[str, Any]:
    if date_debut and date_fin and date_debut > date_fin:
        raise HTTPException(status_code=422, detail="La date de début doit précéder la date de fin.")

    query = db.query(Reclamation).filter(Reclamation.archivee.is_(False))
    if statut is not None:
        query = query.filter(Reclamation.statut == statut)
    if categorie_validee_id is not None:
        query = query.filter(Reclamation.categorie_validee_id == categorie_validee_id)
    if date_debut is not None:
        query = query.filter(Reclamation.date_creation >= date_debut)
    if date_fin is not None:
        query = query.filter(Reclamation.date_creation <= date_fin)
    if reference is not None:
        query = query.filter(Reclamation.reference_unique.contains(reference, autoescape=True))

    total = query.count()
    records = (
        query.order_by(Reclamation.date_creation.desc(), Reclamation.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return {
        "items": [
            {
                "id": record.id,
                "reference_unique": record.reference_unique,
                "statut": record.statut,
                "date_creation": record.date_creation,
                "categorie_validee_id": record.categorie_validee_id,
            }
            for record in records
        ],
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_reclamation(
    payload: ReclamationCreate,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    for _ in range(5):
        reference = f"REC-{datetime.now():%Y%m%d}-{secrets.token_hex(3).upper()}"
        reclamation = Reclamation(
            reference_unique=reference,
            texte=payload.texte,
            reference_commande=payload.reference_commande,
            statut="Nouveau",
            client_id=None,
        )
        db.add(reclamation)
        try:
            db.flush()
            db.add(
                HistoriqueAction(
                    reclamation_id=reclamation.id,
                    action="Création de la réclamation",
                    nouvelle_valeur="Nouveau",
                )
            )
            db.commit()
        except IntegrityError:
            db.rollback()
            continue
        try:
            result = get_classifieur().predict(payload.texte)
        except Exception:
            logger.exception("Classification IA indisponible pour la réclamation %s.", reclamation.id)
            reclamation.statut = "À vérifier"
            db.add(
                HistoriqueAction(
                    reclamation_id=reclamation.id,
                    action="Changement de statut",
                    ancienne_valeur="Nouveau",
                    nouvelle_valeur="À vérifier",
                )
            )
            db.commit()
            return {"reference_suivi": reference}

        category = db.query(Categorie).filter_by(code=result.category_code).first()
        if category is None:
            logger.error(
                "La classification IA a retourné une catégorie inconnue (%s) pour la réclamation %s.",
                result.category_code,
                reclamation.id,
            )
            reclamation.statut = "À vérifier"
            db.add(
                HistoriqueAction(
                    reclamation_id=reclamation.id,
                    action="Changement de statut",
                    ancienne_valeur="Nouveau",
                    nouvelle_valeur="À vérifier",
                )
            )
            db.commit()
            return {"reference_suivi": reference}

        db.add(
            Prediction(
                reclamation_id=reclamation.id,
                categorie_proposee_id=category.id,
                score_confiance=result.score,
                version_modele=result.version,
            )
        )
        if result.score < get_settings().confidence_threshold:
            reclamation.statut = "À vérifier"
            db.add(
                HistoriqueAction(
                    reclamation_id=reclamation.id,
                    action="Changement de statut",
                    ancienne_valeur="Nouveau",
                    nouvelle_valeur="À vérifier",
                )
            )
        db.commit()
        return {"reference_suivi": reference}

    raise RuntimeError("Impossible de generer une reference de suivi unique.")


@router.get("/{reference}", response_model=None)
def get_reclamation(reference: str, db: Session = Depends(get_db)) -> dict | Response:
    reclamation = db.query(Reclamation).filter_by(reference_unique=reference).first()
    if reclamation is None:
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    result = {
        "statut": reclamation.statut,
        "date_creation": reclamation.date_creation,
    }
    if reclamation.categorie_validee_id is not None:
        categorie = db.get(Categorie, reclamation.categorie_validee_id)
        if categorie is not None:
            result["categorie_validee"] = {
                "code": categorie.code,
                "label": categorie.label,
            }
    return result


def _get_internal_reclamation(db: Session, reclamation_id: int) -> Reclamation:
    reclamation = db.get(Reclamation, reclamation_id)
    if reclamation is None:
        raise HTTPException(status_code=404, detail="Réclamation introuvable.")
    return reclamation


def _get_actor(db: Session, current_user: dict[str, Any]) -> User:
    email = current_user.get("sub")
    actor = db.query(User).filter(User.email == email).first() if email else None
    if actor is None:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable.")
    return actor


def _add_history(
    db: Session,
    reclamation_id: int,
    actor_id: int,
    action: str,
    old_value: str | None,
    new_value: str | None,
) -> None:
    db.add(
        HistoriqueAction(
            reclamation_id=reclamation_id,
            agent_id=actor_id,
            action=action,
            ancienne_valeur=old_value,
            nouvelle_valeur=new_value,
        )
    )


@router.get("/gestion/{reclamation_id}", response_model=None)
def get_internal_reclamation(
    reclamation_id: int,
    db: Session = Depends(get_db),
    _current_user: dict[str, Any] = Depends(require_role("Agent", "Responsable")),
) -> dict[str, Any]:
    reclamation = _get_internal_reclamation(db, reclamation_id)
    categorie = (
        db.get(Categorie, reclamation.categorie_validee_id)
        if reclamation.categorie_validee_id is not None
        else None
    )
    service = (
        db.get(Service, categorie.service_id)
        if categorie and categorie.code != "C6" and categorie.service_id
        else None
    )
    predictions = (
        db.query(Prediction)
        .filter(Prediction.reclamation_id == reclamation.id)
        .order_by(Prediction.date.asc(), Prediction.id.asc())
        .all()
    )
    notes = (
        db.query(Note)
        .filter(Note.reclamation_id == reclamation.id)
        .order_by(Note.created_at.asc(), Note.id.asc())
        .all()
    )
    history = (
        db.query(HistoriqueAction)
        .filter(HistoriqueAction.reclamation_id == reclamation.id)
        .order_by(HistoriqueAction.created_at.asc(), HistoriqueAction.id.asc())
        .all()
    )
    return {
        "id": reclamation.id,
        "reference_unique": reclamation.reference_unique,
        "texte": reclamation.texte,
        "reference_commande": reclamation.reference_commande,
        "statut": reclamation.statut,
        "archivee": reclamation.archivee,
        "date_creation": reclamation.date_creation,
        "categorie_validee": (
            {"id": categorie.id, "code": categorie.code, "label": categorie.label}
            if categorie
            else None
        ),
        "service": {"id": service.id, "name": service.name} if service else None,
        "predictions": [
            {
                "id": prediction.id,
                "categorie_proposee_id": prediction.categorie_proposee_id,
                "score_confiance": prediction.score_confiance,
                "version_modele": prediction.version_modele,
                "date": prediction.date,
            }
            for prediction in predictions
        ],
        "notes": [
            {
                "id": note.id,
                "author_id": note.author_id,
                "content": note.content,
                "created_at": note.created_at,
            }
            for note in notes
        ],
        "historique": [
            {
                "id": entry.id,
                "agent_id": entry.agent_id,
                "action": entry.action,
                "ancienne_valeur": entry.ancienne_valeur,
                "nouvelle_valeur": entry.nouvelle_valeur,
                "created_at": entry.created_at,
            }
            for entry in history
        ],
    }


@router.put("/gestion/{reclamation_id}/categorie", response_model=None)
def validate_reclamation_category(
    reclamation_id: int,
    payload: CategorieValidationRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(require_role("Agent", "Responsable")),
) -> dict[str, Any]:
    reclamation = _get_internal_reclamation(db, reclamation_id)
    actor = _get_actor(db, current_user)
    new_category = db.get(Categorie, payload.categorie_id)
    if new_category is None:
        raise HTTPException(status_code=404, detail="Catégorie introuvable.")

    old_category = (
        db.get(Categorie, reclamation.categorie_validee_id)
        if reclamation.categorie_validee_id is not None
        else None
    )
    old_service = db.get(Service, old_category.service_id) if old_category and old_category.service_id else None
    new_service = (
        db.get(Service, new_category.service_id)
        if new_category.code != "C6" and new_category.service_id
        else None
    )

    reclamation.categorie_validee_id = new_category.id
    _add_history(
        db,
        reclamation.id,
        actor.id,
        "Validation ou correction de catégorie",
        old_category.code if old_category else None,
        new_category.code,
    )
    if (old_service.id if old_service else None) != (new_service.id if new_service else None):
        _add_history(
            db,
            reclamation.id,
            actor.id,
            "Affectation au service",
            old_service.name if old_service else None,
            new_service.name if new_service else None,
        )

    if new_category.code == "C6" or new_service is None:
        if reclamation.statut != "À vérifier":
            previous_status = reclamation.statut
            reclamation.statut = "À vérifier"
            _add_history(
                db,
                reclamation.id,
                actor.id,
                "Changement de statut",
                previous_status,
                reclamation.statut,
            )

    db.commit()
    return {
        "categorie_validee": {"id": new_category.id, "code": new_category.code, "label": new_category.label},
        "service": {"id": new_service.id, "name": new_service.name} if new_service else None,
        "statut": reclamation.statut,
    }


_ALLOWED_STATUS_TRANSITIONS = {
    "Nouveau": {"À vérifier", "En cours"},
    "À vérifier": {"En cours"},
    "En cours": {"Résolu"},
    "Résolu": {"Clôturé"},
    "Clôturé": set(),
}


@router.put("/gestion/{reclamation_id}/statut")
def update_reclamation_status(
    reclamation_id: int,
    payload: StatutUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(require_role("Agent", "Responsable")),
) -> dict[str, str]:
    reclamation = _get_internal_reclamation(db, reclamation_id)
    actor = _get_actor(db, current_user)
    if payload.statut == reclamation.statut:
        return {"statut": reclamation.statut}
    if payload.statut not in _ALLOWED_STATUS_TRANSITIONS.get(reclamation.statut, set()):
        raise HTTPException(status_code=409, detail="Transition de statut interdite.")
    if payload.statut == "En cours":
        category = (
            db.get(Categorie, reclamation.categorie_validee_id)
            if reclamation.categorie_validee_id is not None
            else None
        )
        if category is None or category.code == "C6" or category.service_id is None:
            raise HTTPException(status_code=409, detail="Validez une catégorie avec service avant l'affectation.")

    previous_status = reclamation.statut
    reclamation.statut = payload.statut
    _add_history(
        db,
        reclamation.id,
        actor.id,
        "Changement de statut",
        previous_status,
        reclamation.statut,
    )
    db.commit()
    return {"statut": reclamation.statut}


@router.post("/gestion/{reclamation_id}/notes", status_code=status.HTTP_201_CREATED)
def add_internal_note(
    reclamation_id: int,
    payload: NoteInternalCreate,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(require_role("Agent", "Responsable")),
) -> dict[str, Any]:
    reclamation = _get_internal_reclamation(db, reclamation_id)
    actor = _get_actor(db, current_user)
    note = Note(reclamation_id=reclamation.id, author_id=actor.id, content=payload.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return {
        "id": note.id,
        "author_id": note.author_id,
        "content": note.content,
        "created_at": note.created_at,
    }


@router.post("/gestion/{reclamation_id}/archiver")
def archive_reclamation(
    reclamation_id: int,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(require_role("Agent", "Responsable")),
) -> dict[str, bool]:
    reclamation = _get_internal_reclamation(db, reclamation_id)
    actor = _get_actor(db, current_user)
    if not reclamation.archivee:
        reclamation.archivee = True
        _add_history(
            db,
            reclamation.id,
            actor.id,
            "Archivage de la réclamation",
            "False",
            "True",
        )
        db.commit()
    return {"archivee": reclamation.archivee}
