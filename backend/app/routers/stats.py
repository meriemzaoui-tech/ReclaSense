from fastapi import APIRouter

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/dashboard")
def dashboard_stats() -> dict:
    return {"message": "Statistiques dashboard à implémenter"}


@router.get("/reclamations")
def reclamations_stats() -> dict:
    return {"message": "Statistiques réclamations à implémenter"}
