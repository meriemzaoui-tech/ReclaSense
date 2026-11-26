# RéclaSense – État du projet

Dernière mise à jour : 26 novembre 2026

## Contexte

PFE « RéclaSense – Classification intelligente des réclamations clients multilingues » : plateforme web de gestion des réclamations (entreprise marocaine fictive de e-commerce) avec un module NLP qui propose une catégorie (C1 à C6). Langues : français, arabe standard, darija (caractères arabes ; romanisée en option).

Documents de référence dans `docs/` : cahier des charges et dossier de conception, diagrammes (cas d'utilisation, séquence, activité, modèle de données). **Les respecter.**

## Règles métier à respecter

- La catégorie proposée par l'IA n'est **jamais** la décision finale. La catégorie validée par l'agent est stockée **séparément** de la prédiction.
- La validation humaine est **obligatoire** avant l'affectation, même si le score est élevé.
- Le service concerné est déterminé à partir de la **catégorie validée** (règle configurable).
- Confiance < seuil → statut « À vérifier » (file de vérification). C6 « Autre / non classable » n'est **pas** une valeur par défaut.
- Si le module IA est indisponible : aucune prédiction enregistrée, statut « À vérifier », traitement manuel possible.
- Statuts : Nouveau, À vérifier, En cours, Résolu, Clôturé.
- `HistoriqueAction` : validation/correction de catégorie, affectation au service, changements de statut.
- Une prédiction conserve le score de confiance et la version du modèle ; une réclamation peut avoir plusieurs prédictions.
- Mots de passe stockés hachés. `.env` n'est jamais commité.

## Stack

- Base de données : **MySQL 8.0** (au lieu de PostgreSQL proposé dans la fiche)
- Back-end : Python + FastAPI, SQLAlchemy, Alembic
- IA / NLP : scikit-learn (baseline TF-IDF + régression logistique / SVM) ; modèles Hugging Face en comparaison
- Front-end : React + TypeScript (Vite) – pas encore initialisé
- Conteneurisation : Docker Compose
- Tests : pytest (back-end), Vitest (front-end)
- Environnement : Python 3.15.0, Node v24.19.0 / npm 11.17.0, VS Code

## Structure

- `backend/` : API FastAPI (`app/`), migrations Alembic
- `ml/` : corpus, entraînement et évaluation
- `frontend/` : à initialiser
- `docs/` : documents de conception
- `docker-compose.yml`, `.env` (non versionné), `.env.example`

## Fait

- [x] Environnement installé (Python, Node, MySQL, VS Code)
- [x] Base MySQL `reclasense` et utilisateur dédié ; `.env` créé, connexion validée
- [x] Structure du projet (backend et ml) ; venv et dépendances installées
- [x] API FastAPI lancée avec uvicorn ; Swagger `/docs` accessible (route `/health`)
- [x] Migration Alembic initiale : 8 tables (users, categories, services, reclamations, predictions, historique_actions, notes, alembic_version)
- [x] Seed (`python -m app.seed`) : catégories C1–C6, services, compte Responsable
- [x] Dépôt Git initialisé, `.gitignore` vérifié (`.env` ignoré)
- [ ] Premier commit

## À faire (dans cet ordre)

1. Raccorder les routers dans `main.py` : authentification (login, rôles Agent / Responsable), puis réclamations (dépôt avec référence de suivi, suivi par référence, liste/filtres/détail, validation ou correction de la catégorie, affectation, statuts, historique, notes, tableau de bord)
2. Interface `Classifieur` + seuil de confiance + comportement si IA indisponible
3. Tests pytest du back-end
4. Initialiser le front-end Vite + React + TypeScript (FR avec option arabe RTL)
5. GitHub, Docker Compose
6. Corpus annoté + guide d'annotation, baseline TF-IDF, évaluation par langue, puis comparaison avec des modèles Hugging Face
7. Documentation d'installation et rapport final

## Commandes (à adapter si besoin)

Depuis `backend/` avec le venv activé :

- Lancer l'API : `uvicorn app.main:app --reload`
- Migrations : `alembic upgrade head`
- Seed : `python -m app.seed`
- Tests : `pytest`

Front-end (quand il existera) : `npm install` puis `npm run dev`.

## Points à confirmer avec l'encadrant

- Le client a-t-il un compte (rôle Client) ou suit-il son dossier uniquement avec la référence de suivi ?
- Quels services prévoir, et quelle association catégorie → service (notamment C6) ?
- La darija romanisée (facultative) est-elle incluse dans le corpus ?

## Rapports d'avancement (Google Classroom)

15 novembre, 6 décembre, 27 décembre 2026 ; 17 janvier, 7 février, 28 février, 21 mars 2027.
