from sqlalchemy import Column, Integer, String, Enum
from sqlalchemy.orm import declarative_mixin

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum("Client", "Agent", "Responsable", name="user_role"), nullable=False)
    full_name = Column(String(255), nullable=True)
