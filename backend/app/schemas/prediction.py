from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PredictionBase(BaseModel):
    reclamation_id: int
    categorie_proposee_id: int
    score_confiance: float = Field(..., ge=0.0, le=1.0)
    version_modele: str = "unknown"


class PredictionCreate(PredictionBase):
    pass


class PredictionRead(PredictionBase):
    id: int
    date: datetime
    model_config = ConfigDict(from_attributes=True)
