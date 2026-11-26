from __future__ import annotations

from typing import Any


def add_historique_action(reclamation_id: int, action: str, agent_id: int | None = None) -> dict[str, Any]:
    """Ajoute une ligne dans l'historique de suivi d'une réclamation."""
    return {
        "reclamation_id": reclamation_id,
        "agent_id": agent_id,
        "action": action,
        "message": "À implémenter",
    }


def get_historique(reclamation_id: int) -> list[dict[str, Any]]:
    return [{"reclamation_id": reclamation_id, "action": "historique_init", "message": "À implémenter"}]
