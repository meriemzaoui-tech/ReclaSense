# ReclaSense

Plateforme de gestion des réclamations clients multilingues (français, arabe et darija), avec proposition de catégorie par un modèle NLP et validation humaine obligatoire.

## Prérequis

- Python 3.12 ou plus récent
- Node.js 20 ou plus récent et npm
- MySQL 8.0, local ou via Docker Compose
- Git

Le modèle sklearn utilisé par défaut est versionné dans `ml/models/` avec ses métadonnées. Le back-end reste utilisable si le fichier du modèle est absent ou si l’inférence échoue : aucune prédiction n’est enregistrée et la réclamation passe à « À vérifier ».

## Installation locale (PowerShell)

Depuis la racine du dépôt :

```powershell
Copy-Item .env.example .env
```

Modifier `.env` : renseigner les identifiants MySQL, un `JWT_SECRET` aléatoire et `SEED_ADMIN_PASSWORD`. Le fichier `.env` ne doit pas être commité.

Pour démarrer MySQL avec Docker :

```powershell
docker compose up -d db
```

Installer les dépendances du back-end :

```powershell
Set-Location backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Migrations et données initiales

Depuis `backend/`, avec le venv activé et MySQL disponible :

```powershell
alembic upgrade head
python -m app.seed
```

La migration `20261218_01` ajoute `users.actif` (actif par défaut) ; elle n’est pas appliquée automatiquement au démarrage. Le seed initialise les catégories C1–C6, les services et le compte Responsable `admin@reclasense.local`, avec le mot de passe configuré par `SEED_ADMIN_PASSWORD`.

## Lancement de l’API

Depuis `backend/`, avec le venv activé :

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Santé : <http://127.0.0.1:8000/health>
- Documentation interactive : <http://127.0.0.1:8000/docs>

Le seuil de confiance se configure avec `CONFIDENCE_THRESHOLD` (0,75 par défaut). Le chemin du modèle peut être remplacé par `CLASSIFIER_MODEL_PATH`. Une prédiction au-dessous du seuil est conservée, mais le dossier passe à « À vérifier ». C6 n’est jamais utilisée comme valeur de repli.

## Routes back-end principales

- `POST /reclamations/` : dépôt d’une réclamation et proposition IA si disponible
- `GET /stats/dashboard` et `GET /stats/reclamations` : indicateurs pour les rôles Agent et Responsable ; filtres optionnels `date_debut` et `date_fin` au format date-heure ISO 8601
- `/agents/` : création, liste, détail, désactivation, réactivation et dossiers d’agents ; accès Responsable uniquement
- `POST /auth/login` : connexion ; les comptes inactifs ne peuvent pas se connecter
- L’inscription publique `/auth/register` est supprimée : le Responsable crée les comptes Agent via `POST /agents/`

Les statistiques de catégorie utilisent uniquement les catégories validées. Le taux de correction compare la catégorie validée à la dernière catégorie proposée ; le délai moyen de résolution est exprimé en heures. Les dates de période filtrent les réclamations selon leur date de création.

## Tests

Depuis `backend/`, avec le venv activé :

```powershell
python -m pytest -q
```

Les tests utilisent une base SQLite temporaire et n’exigent pas de migration MySQL préalable.

## Lancement du front-end

Dans un second terminal, depuis la racine du dépôt :

```powershell
Set-Location frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Vite démarre sur <http://localhost:5173>. `VITE_API_URL` désigne l’URL de l’API (par défaut `http://127.0.0.1:8000`). Pour produire le build de vérification :

```powershell
npm run build
```

L’interface utilise Cairo, la charte de `docs/design.md`, et mémorise la langue choisie (français ou arabe). Les parcours dépôt, suivi et espace de travail sont pour l’instant des écrans de base.
