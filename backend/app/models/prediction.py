from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.sql import func

from app.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    reclamation_id = Column(Integer, ForeignKey("reclamations.id"), nullable=False, index=True)
    categorie_proposee_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)
    score_confiance = Column(Float, nullable=False)
    version_modele = Column(String(100), nullable=False, default="unknown")
    date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
