from datetime import datetime
import secrets

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.categorie import Categorie
from app.models.historique_action import HistoriqueAction
from app.models.reclamation import Reclamation
from app.schemas.reclamation import ReclamationCreate

router = APIRouter(prefix="/reclamations", tags=["reclamations"])


@router.get("/")
def list_reclamations() -> dict:
    return {"message": "Liste des réclamations à implémenter"}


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
        return {"reference_suivi": reference}

    raise RuntimeError("Impossible de générer une référence de suivi unique.")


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
