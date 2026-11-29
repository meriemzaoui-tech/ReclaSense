from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ReclamationBase(BaseModel):
    reference_unique: str
    texte: str
    reference_commande: str | None = None
    statut: str = "Nouveau"
    archivee: bool = False
    client_id: int | None = None
    categorie_validee_id: int | None = None


class ReclamationCreate(BaseModel):
    texte: str = Field(min_length=10, max_length=5000)
    reference_commande: str | None = Field(default=None, max_length=100)

    @field_validator("texte", mode="before")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    model_config = ConfigDict(extra="forbid")


class ReclamationRead(ReclamationBase):
    id: int
    date_creation: datetime
    model_config = ConfigDict(from_attributes=True)
