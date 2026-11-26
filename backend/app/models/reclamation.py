from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, Enum
from sqlalchemy.sql import func

from app.database import Base


class Reclamation(Base):
    __tablename__ = "reclamations"

    id = Column(Integer, primary_key=True, index=True)
    reference_unique = Column(String(100), unique=True, nullable=False, index=True)
    texte = Column(Text, nullable=False)
    reference_commande = Column(String(100), nullable=True)
    statut = Column(
        Enum("Nouveau", "À vérifier", "En cours", "Résolu", "Clôturé", name="reclamation_statut"),
        default="Nouveau",
        nullable=False,
    )
    archivee = Column(Boolean, default=False, nullable=False)
    date_creation = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    client_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    categorie_validee_id = Column(Integer, ForeignKey("categories.id"), nullable=True, index=True)
