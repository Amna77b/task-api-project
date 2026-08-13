# Task API — Projet DevOps #1

Petite API REST de gestion de tâches (CRUD), écrite en Flask, connectée à
PostgreSQL, entièrement conteneurisée avec Docker et Docker Compose.

Ce projet est la première étape d'une roadmap DevOps : Docker → CI/CD →
Kubernetes → Monitoring → Infrastructure as Code.

## Stack technique

- **Python 3.12 / Flask** — API REST
- **PostgreSQL 16** — base de données
- **SQLAlchemy** — ORM
- **Docker / Docker Compose** — conteneurisation et orchestration locale

## Prérequis

- Docker Desktop installé et lancé (avec le moteur WSL2 sous Windows)

## Lancer le projet

```bash
docker compose up --build
```

Cette commande :
1. build l'image de l'API à partir du `Dockerfile`
2. démarre PostgreSQL (avec un volume persistant pour les données)
3. démarre l'API une fois que la base est prête (healthcheck)

L'API est ensuite disponible sur **http://localhost:5000**

Pour arrêter :

```bash
docker compose down
```

Pour tout arrêter **et supprimer les données** :

```bash
docker compose down -v
```

## Endpoints disponibles

| Méthode | Route | Description |
|---|---|---|
| GET | `/health` | Vérifie que l'API répond |
| GET | `/tasks` | Liste toutes les tâches |
| GET | `/tasks/<id>` | Récupère une tâche par son id |
| POST | `/tasks` | Crée une tâche |
| PUT | `/tasks/<id>` | Met à jour une tâche |
| DELETE | `/tasks/<id>` | Supprime une tâche |

## Exemples avec curl

**Créer une tâche :**
```bash
curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Apprendre Docker", "description": "Finir le projet 1"}'
```

**Lister les tâches :**
```bash
curl http://localhost:5000/tasks
```

**Marquer une tâche comme terminée :**
```bash
curl -X PUT http://localhost:5000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"done": true}'
```

**Supprimer une tâche :**
```bash
curl -X DELETE http://localhost:5000/tasks/1
```

## Structure du projet

```
task-api-project/
├── app.py                # Code de l'API Flask
├── requirements.txt      # Dépendances Python
├── Dockerfile             # Image de l'API
├── docker-compose.yml     # Orchestration API + PostgreSQL
└── README.md
```

## Ce que ce projet démontre (pour le portfolio)

- Écriture d'un `Dockerfile` optimisé (mise en cache des layers)
- Orchestration multi-conteneurs avec `docker-compose.yml`
- Gestion des dépendances entre services (`healthcheck` + `depends_on`)
- Persistance des données avec un volume Docker
- Configuration via variables d'environnement (bonne pratique 12-factor app)

## Tests automatisés (Projet 2)

Le dossier `tests/` contient une suite pytest qui couvre tous les
endpoints (création, lecture, mise à jour, suppression, cas d'erreur).
Les tests tournent contre une vraie base PostgreSQL, pas une simulation.

### Lancer les tests en local

Démarre d'abord une base de données (via docker-compose, ou une instance
Postgres locale), puis :

```bash
pip install -r requirements-dev.txt

export DB_USER=postgres
export DB_PASSWORD=postgres
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=tasksdb_test

pytest -v
```

## Pipeline CI/CD (Projet 2)

Le fichier `.github/workflows/ci.yml` définit un pipeline GitHub Actions
qui se déclenche à chaque push ou pull request sur `main` :

1. **Job `test`** — démarre un conteneur PostgreSQL temporaire (service
   GitHub Actions), installe les dépendances, lance `pytest`
2. **Job `build-and-push`** — si les tests passent et qu'on est sur
   `main`, build l'image Docker et la pousse sur GitHub Container
   Registry (`ghcr.io`), taguée `latest` et avec le SHA du commit

### Pour l'activer sur ton repo

1. Pousse ce projet sur GitHub (avec le dossier `.github/workflows/`
   inclus — GitHub le détecte automatiquement)
2. Aucune configuration supplémentaire n'est nécessaire : le token
   `GITHUB_TOKEN` utilisé pour pousser sur `ghcr.io` est fourni
   automatiquement par GitHub Actions
3. Va dans l'onglet **Actions** de ton repo pour voir le pipeline
   tourner à chaque push
4. Vérifie que le package apparaît dans l'onglet **Packages** de ton
   profil GitHub une fois le premier push sur `main` terminé

## Ce que le Projet 2 démontre (pour le portfolio)

- Écriture de tests automatisés couvrant les cas nominaux et les cas
  d'erreur (bonne pratique de qualité logicielle)
- Intégration continue : tests exécutés automatiquement à chaque
  changement de code
- Utilisation d'un service container en CI (Postgres) pour tester dans
  des conditions proches de la production
- Déploiement continu de l'image Docker vers un registre (GitHub
  Container Registry)
- Bonne pratique : ne pousser l'image que si les tests passent, et
  seulement depuis la branche principale

## Prochaine étape

Projet 3 de la roadmap : déployer cette application sur un cluster
Kubernetes local (minikube), avec les manifests Deployment, Service,
ConfigMap et Secret, puis les convertir en Helm chart.