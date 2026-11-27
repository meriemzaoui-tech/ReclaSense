from fastapi import APIRouter, Depends

from app.security import require_role

router = APIRouter(
    prefix="/stats", tags=["stats"], dependencies=[Depends(require_role("Agent", "Responsable"))]
)


@router.get("/dashboard")
def dashboard_stats() -> dict:
    return {"message": "Statistiques dashboard à implémenter"}


@router.get("/reclamations")
def reclamations_stats() -> dict:
    return {"message": "Statistiques réclamations à implémenter"}
