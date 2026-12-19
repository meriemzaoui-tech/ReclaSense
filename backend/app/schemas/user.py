from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    email: EmailStr
    full_name: str | None = None
    role: str = "Client"


class UserCreate(UserBase):
    password: str


class UserRead(UserBase):
    id: int
    created_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)


class AgentCreate(BaseModel):
    email: EmailStr
    full_name: str | None = Field(default=None, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    model_config = ConfigDict(extra="forbid")


class AgentRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str | None
    role: str
    actif: bool
    model_config = ConfigDict(from_attributes=True)
