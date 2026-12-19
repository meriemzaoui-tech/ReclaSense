from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.historique_action import HistoriqueAction
from app.models.reclamation import Reclamation
from app.models.user import User
from app.schemas.user import AgentCreate, AgentRead
from app.security import require_role
from app.security import hash_password

router = APIRouter(
    prefix="/agents", tags=["agents"], dependencies=[Depends(require_role("Responsable"))]
)


@router.get("/")
def list_agents(db: Session = Depends(get_db)) -> list[dict]:
    agents = db.query(User).filter(User.role == "Agent").order_by(User.id).all()
    return [AgentRead.model_validate(agent).model_dump(mode="json") for agent in agents]


@router.get("/{agent_id}")
def get_agent(agent_id: int, db: Session = Depends(get_db)) -> dict:
    agent = _get_agent(db, agent_id)
    return AgentRead.model_validate(agent).model_dump(mode="json")


@router.get("/{agent_id}/dossiers")
def get_agent_dossiers(agent_id: int, db: Session = Depends(get_db)) -> list[dict]:
    _get_agent(db, agent_id)
    claims = (
        db.query(Reclamation)
        .join(HistoriqueAction, HistoriqueAction.reclamation_id == Reclamation.id)
        .filter(HistoriqueAction.agent_id == agent_id)
        .distinct()
        .order_by(Reclamation.date_creation.desc(), Reclamation.id.desc())
        .all()
    )
    return [
        {
            "id": claim.id,
            "reference_unique": claim.reference_unique,
            "statut": claim.statut,
            "date_creation": claim.date_creation,
        }
        for claim in claims
    ]


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_agent(payload: AgentCreate, db: Session = Depends(get_db)) -> dict:
    if db.query(User).filter(User.email == payload.email).first() is not None:
        raise HTTPException(status_code=409, detail="Cette adresse email est déjà utilisée.")

    agent = User(
        email=str(payload.email),
        password_hash=hash_password(payload.password),
        role="Agent",
        full_name=payload.full_name,
        actif=True,
    )
    db.add(agent)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Cette adresse email est déjà utilisée.") from exc
    db.refresh(agent)
    return AgentRead.model_validate(agent).model_dump(mode="json")


@router.patch("/{agent_id}/desactiver")
def deactivate_agent(agent_id: int, db: Session = Depends(get_db)) -> dict:
    agent = _get_agent(db, agent_id)
    agent.actif = False
    db.commit()
    return AgentRead.model_validate(agent).model_dump(mode="json")


@router.patch("/{agent_id}/reactiver")
def reactivate_agent(agent_id: int, db: Session = Depends(get_db)) -> dict:
    agent = _get_agent(db, agent_id)
    agent.actif = True
    db.commit()
    return AgentRead.model_validate(agent).model_dump(mode="json")


def _get_agent(db: Session, agent_id: int) -> User:
    agent = db.query(User).filter(User.id == agent_id, User.role == "Agent").first()
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent introuvable.")
    return agent
