from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.agents import router as agents_router
from app.routers.auth import router as auth_router
from app.routers.reclamations import router as reclamations_router
from app.routers.stats import router as stats_router

app = FastAPI(title="ReclaSense API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(reclamations_router)
app.include_router(agents_router)
app.include_router(stats_router)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "reclasense-backend"}
