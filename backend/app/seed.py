from __future__ import annotations

import os
from typing import Any

from sqlalchemy import exists

from app.config import get_settings
from app.database import SessionLocal
from app.models.categorie import Categorie
from app.models.service import Service
from app.models.user import User
from app.security import hash_password

settings = get_settings()

CATEGORIES = [
    ("C1", "Paiement et facturation"),
    ("C2", "Livraison et suivi"),
    ("C3", "Produit et conformité"),
    ("C4", "Retour et remboursement"),
    ("C5", "Service client"),
    ("C6", "Autre / non classable"),
]

SERVICE_BY_CATEGORY = {
    "C1": "Facturation",
    "C2": "Logistique",
    "C3": "Qualité",
    "C4": "Retours",
    "C5": "Client",
    "C6": None,
}


def _bool_to_status(existing: bool) -> str:
    return "crée" if not existing else "ignoré"


def ensure_categories(db) -> list[dict[str, Any]]:
    created_or_ignored: list[dict[str, Any]] = []
    for code, label in CATEGORIES:
        category = db.query(Categorie).filter_by(code=code).first()
        service_name = SERVICE_BY_CATEGORY[code]
        service = db.query(Service).filter_by(name=service_name).first() if service_name else None
        exists_value = category is not None
        if exists_value:
            category.service_id = service.id if service else None
            created_or_ignored.append({"type": "categorie", "code": code, "status": "ignoré", "label": label})
            continue

        category = Categorie(
            code=code,
            label=label,
            service_id=service.id if service else None,
        )
        db.add(category)
        created_or_ignored.append({"type": "categorie", "code": code, "status": "crée", "label": label})

    db.commit()
    return created_or_ignored


def ensure_services(db) -> list[dict[str, Any]]:
    created_or_ignored: list[dict[str, Any]] = []
    for code, service_name in SERVICE_BY_CATEGORY.items():
        if service_name is None:
            continue
        exists_value = db.query(exists().where(Service.name == service_name)).scalar()
        if exists_value:
            created_or_ignored.append({"type": "service", "code": code, "service": service_name, "status": "ignoré"})
            continue

        service = Service(name=service_name, description=f"Service associé à la catégorie {code}.")
        db.add(service)
        created_or_ignored.append({"type": "service", "code": code, "service": service_name, "status": "crée"})

    db.commit()
    return created_or_ignored


def ensure_admin_user(db) -> dict[str, Any]:
    admin_email = "admin@reclasense.local"
    password_value = os.getenv("SEED_ADMIN_PASSWORD") or settings.seed_admin_password
    if not password_value:
        raise RuntimeError("SEED_ADMIN_PASSWORD est requis pour créer le compte administrateur.")

    existing = db.query(User).filter_by(email=admin_email).first()
    if existing:
        return {"type": "user", "email": admin_email, "status": "ignoré", "role": existing.role}

    user = User(
        email=admin_email,
        password_hash=hash_password(password_value),
        role="Responsable",
        full_name="Administrateur ReclaSense",
    )
    db.add(user)
    db.commit()
    return {"type": "user", "email": admin_email, "status": "crée", "role": "Responsable"}


def main() -> None:
    print("Démarrage du seed ReclaSense...")
    db = SessionLocal()
    try:
        services = ensure_services(db)
        categories = ensure_categories(db)
        admin = ensure_admin_user(db)

        print("\nRésultat du seed :")
        for item in categories:
            print(f"- Catégorie {item['code']} : {item['status']}")
        for item in services:
            print(f"- Service {item['service']} ({item['code']}) : {item['status']}")
        print(f"- Utilisateur {admin['email']} ({admin['role']}) : {admin['status']}")
        print("\nSeed terminé.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
