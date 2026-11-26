from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HistoriqueActionBase(BaseModel):
    reclamation_id: int
    agent_id: int | None = None
    action: str


class HistoriqueActionCreate(HistoriqueActionBase):
    pass


class HistoriqueActionRead(HistoriqueActionBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
