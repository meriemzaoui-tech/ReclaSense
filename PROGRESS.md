# RéclaSense – État du projet

Dernière mise à jour : 19 décembre 2026

## Contexte

PFE « RéclaSense – Classification intelligente des réclamations clients multilingues » : application de gestion des réclamations d’une entreprise e-commerce fictive, avec proposition de catégorie C1–C6 par un modèle NLP. Langues visées : français, arabe standard et darija.

Documents de conception et diagrammes : `docs/`. La proposition IA ne remplace jamais la décision de l’agent.

## Stack et structure

- Back-end : Python, FastAPI, SQLAlchemy et Alembic (`backend/`)
- Base : MySQL 8.0
- IA : scikit-learn, TF-IDF ; modèle et métadonnées dans `ml/models/`
- Front-end : React, TypeScript, Vite, Tailwind CSS, React Router, i18next, Axios, Lucide et Recharts (`frontend/`)
- Tests back-end : pytest
- Configuration locale : `.env` à la racine (ignoré par Git), modèle optionnel

## État réalisé

- API FastAPI raccordée : authentification, réclamations, agents, statistiques et santé.
- Dépôt de réclamation avec référence de suivi, prédiction persistée (catégorie proposée, confiance et version du modèle), lorsque l’inférence réussit.
- Seuil `CONFIDENCE_THRESHOLD` (0,75 par défaut) : un score inférieur mène à « À vérifier ». Modèle absent ou erreur d’inférence : aucune prédiction enregistrée, statut « À vérifier » et dépôt accepté. C6 n’est pas une valeur de repli.
- Catégorie proposée distincte de la catégorie validée ; l’affectation dépend de la catégorie validée.
- Statistiques accessibles aux rôles Agent et Responsable : volume, répartition par statut et catégorie validée, taux de correction, délai moyen de résolution en heures et dossiers « À vérifier ». Filtres de période fondés sur la date de création.
- Gestion des comptes Agent réservée au Responsable : création avec mot de passe haché, liste, détail, désactivation, réactivation et dossiers dérivés de `HistoriqueAction`.
- `/auth/register` supprimée au profit de `POST /agents/`. Les comptes inactifs ne peuvent pas se connecter.
- Migration `20261218_01_user_actif.py` créée pour ajouter `users.actif`, avec valeur par défaut active. **À appliquer** sur les bases existantes ; elle n’a pas été exécutée dans cette tâche.
- Routes de réclamations : dépôt, suivi, liste/filtres, détail interne, validation/correction de catégorie, changement de statut, historique, notes et archivage logique.
- Tests : `python -m pytest -q` depuis `backend/` — 65 tests passent.
- Socle front-end initialisé : thème Tailwind conforme à `docs/design.md`, composants communs, layouts public/espace personnel, français/arabe avec RTL, client API et authentification par rôle.
- Connexion branchée sur `POST /auth/login` puis `GET /auth/me` ; accueil public prêt, autres écrans métier encore vides.
- CORS autorise `http://localhost:5173` pour l’API.

## Prochaines étapes du projet

1. Relier les écrans de dépôt, suivi, réclamations, statistiques et gestion d’agents aux routes API.
2. Valider l’association catégorie → service et le jeu de données avec l’encadrant.
3. Enrichir le corpus annoté, évaluer la baseline par langue et comparer d’autres modèles NLP.
4. Finaliser le déploiement Docker et la documentation de livraison.
5. Préparer le rapport final et les soutenances.

## Commandes back-end

Depuis la racine :

```powershell
Copy-Item .env.example .env
```

Renseigner les paramètres MySQL, `JWT_SECRET` et `SEED_ADMIN_PASSWORD` dans `.env`. MySQL peut être démarré par `docker compose up -d db`.

Installation, depuis la racine :

```powershell
Set-Location backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Depuis `backend/`, avec le venv activé et la base disponible :

```powershell
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
python -m pytest -q
```

`alembic upgrade head` applique notamment la migration `20261218_01` sur une base existante. Le seed crée les catégories/services et le Responsable `admin@reclasense.local`. La documentation interactive est disponible à `/docs`.

## Références de conception

Les documents métier et diagrammes de référence sont conservés dans `docs/`. Les règles à préserver : validation humaine obligatoire, catégorie proposée distincte de la catégorie validée, aucun repli sur C6 et traitement manuel possible lorsque l’IA est indisponible.
