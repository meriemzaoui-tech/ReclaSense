from sqlalchemy import Column, Integer, String

from app.database import Base


class Categorie(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False)
    label = Column(String(255), nullable=False)
