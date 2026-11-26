from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NoteBase(BaseModel):
    reclamation_id: int
    author_id: int
    content: str


class NoteCreate(NoteBase):
    pass


class NoteRead(NoteBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
