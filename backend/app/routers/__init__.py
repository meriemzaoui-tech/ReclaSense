from .agents import router as agents_router
from .auth import router as auth_router
from .reclamations import router as reclamations_router
from .stats import router as stats_router

__all__ = [
    "auth_router",
    "reclamations_router",
    "agents_router",
    "stats_router",
]
