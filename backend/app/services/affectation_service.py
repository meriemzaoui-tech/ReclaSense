from __future__ import annotations

from typing import Any


def affecter_reclamation(reclamation_id: int, agent_id: int) -> dict[str, Any]:
    """Service d'affectation d'une réclamation à un agent."""
    return {
        "reclamation_id": reclamation_id,
        "agent_id": agent_id,
        "status": "affectee",
        "message": "À implémenter",
    }


def reaffecter_reclamation(reclamation_id: int, agent_id: int) -> dict[str, Any]:
    return affecter_reclamation(reclamation_id, agent_id)
