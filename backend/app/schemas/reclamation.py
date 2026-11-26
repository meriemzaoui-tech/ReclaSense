from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReclamationBase(BaseModel):
    reference_unique: str
    texte: str
    reference_commande: str | None = None
    statut: str = "Nouveau"
    archivee: bool = False
    client_id: int
    categorie_validee_id: int | None = None


class ReclamationCreate(ReclamationBase):
    pass


class ReclamationRead(ReclamationBase):
    id: int
    date_creation: datetime
    model_config = ConfigDict(from_attributes=True)
