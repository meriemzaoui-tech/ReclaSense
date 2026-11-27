from fastapi import APIRouter, Depends

from app.security import require_role

router = APIRouter(
    prefix="/agents", tags=["agents"], dependencies=[Depends(require_role("Agent", "Responsable"))]
)


@router.get("/")
def list_agents() -> dict:
    return {"message": "Liste des agents à implémenter"}


@router.get("/{agent_id}")
def get_agent(agent_id: int) -> dict:
    return {"agent_id": agent_id, "message": "Détail d'un agent à implémenter"}


@router.get("/{agent_id}/dossiers")
def get_agent_dossiers(agent_id: int) -> dict:
    return {"agent_id": agent_id, "message": "Dossiers d'un agent à implémenter"}
