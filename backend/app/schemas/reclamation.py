from datetime import datetime

from typing import Literal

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


class CategorieValidationRequest(BaseModel):
    categorie_id: int = Field(gt=0)


class StatutUpdateRequest(BaseModel):
    statut: Literal["Nouveau", "À vérifier", "En cours", "Résolu", "Clôturé"]


class NoteInternalCreate(BaseModel):
    content: str = Field(min_length=1, max_length=5000)

    @field_validator("content", mode="before")
    @classmethod
    def strip_content(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    model_config = ConfigDict(extra="forbid")


class ReclamationRead(ReclamationBase):
    id: int
    date_creation: datetime
    model_config = ConfigDict(from_attributes=True)
