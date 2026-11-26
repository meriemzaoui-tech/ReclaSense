from fastapi import APIRouter

router = APIRouter(prefix="/reclamations", tags=["reclamations"])


@router.get("/")
def list_reclamations() -> dict:
    return {"message": "Liste des réclamations à implémenter"}


@router.post("/")
def create_reclamation() -> dict:
    return {"message": "Création d'une réclamation à implémenter"}


@router.get("/{reclamation_id}")
def get_reclamation(reclamation_id: int) -> dict:
    return {"reclamation_id": reclamation_id, "message": "Détail de la réclamation à implémenter"}
