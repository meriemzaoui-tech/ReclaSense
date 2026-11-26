from fastapi import APIRouter

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("/")
def list_agents() -> dict:
    return {"message": "Liste des agents à implémenter"}


@router.get("/{agent_id}")
def get_agent(agent_id: int) -> dict:
    return {"agent_id": agent_id, "message": "Détail d'un agent à implémenter"}


@router.get("/{agent_id}/dossiers")
def get_agent_dossiers(agent_id: int) -> dict:
    return {"agent_id": agent_id, "message": "Dossiers d'un agent à implémenter"}
