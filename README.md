# ReclaSense

Plateforme web de classification de réclamations clients multilingues (français, arabe, darija).

## Stack
- Front-end: React + TypeScript + Vite
- Back-end: Python + FastAPI
- Base de données: MySQL + SQLAlchemy + Alembic
- IA: scikit-learn (TF-IDF + régression logistique / SVM linéaire)
- Tests: pytest / Vitest
- Déploiement: Docker Compose

## Structure du projet

- backend/: API FastAPI, modèles SQLAlchemy, schémas Pydantic, routes, services, sécurité
- ml/: pipeline de données et entraînement du modèle de classification
- frontend/: application React + TypeScript
- docs/: documentations et diagrammes

## Installation

1. Copier le fichier .env.example vers .env
2. Configurer les variables MySQL et JWT
3. Installer les dépendances backend et frontend
4. Démarrer la base MySQL et les services

## Commandes

### Backend
cd reclasense/backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

### Frontend
cd reclasense/frontend
npm install
npm run dev -- --host 0.0.0.0

### MySQL via Docker Compose
cd reclasense
docker compose up -d db

## Rôles et catégories
- Rôles: Client, Agent, Responsable
- Statuts: Nouveau, À vérifier, En cours, Résolu, Clôturé
- Catégories: C1 à C6

## Notes
- Le module IA est abstrait dans le service de classification.
- Si le modèle est absent, l'application reste utilisable manuellement.
