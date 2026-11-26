from pydantic import BaseModel, ConfigDict


class CategorieBase(BaseModel):
    code: str
    label: str


class CategorieCreate(CategorieBase):
    pass


class CategorieRead(CategorieBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
