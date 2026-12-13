# 🎬 NoSQL Movies Project

API REST de gestion et d'analyse de films développée avec **Python, FastAPI, MongoDB et Neo4j**, dans le cadre du module *NoSQL & Modern Data Stack*.

## 1. Présentation du projet

Le projet consiste à développer une application permettant d'interroger et de manipuler des données provenant de deux bases de données NoSQL complémentaires :

- **MongoDB Atlas** : stockage et gestion des informations détaillées des films.
- **Neo4j Sandbox** : représentation des relations entre les personnes, les films et les évaluations.

Une API REST développée avec **FastAPI** permet d'accéder aux données et de réaliser des opérations sur ces deux bases.

### Objectifs

L'application propose six fonctionnalités principales :

1. Lister les films enregistrés dans MongoDB.
2. Rechercher un film par son titre ou un acteur.
3. Modifier les informations d'un film.
4. Compter les films communs entre MongoDB et Neo4j.
5. Lister les personnes ayant évalué un film.
6. Consulter les films évalués par une personne, avec leurs notes et commentaires.

## 2. Architecture technique

### Technologies utilisées

| Technologie | Rôle |
|---|---|
| Python | Langage de programmation |
| FastAPI | Développement de l'API REST |
| MongoDB Atlas | Base de données orientée documents |
| PyMongo | Connexion et manipulation de MongoDB |
| Neo4j Sandbox | Base de données orientée graphes |
| Cypher | Langage de requête Neo4j |
| Requests | Communication HTTP avec Neo4j |
| Docker | Conteneurisation du backend |
| Docker Compose | Orchestration du lancement du backend |
| Swagger / OpenAPI | Documentation et test de l'API |
| Git / GitHub | Gestion de versions et collaboration |

### Architecture générale

```text
                   UTILISATEUR
                       |
                       v
                 API REST / HTTP
                       |
                       v
                 +-------------+
                 |   FASTAPI   |
                 |   Python    |
                 +-------------+
                       |
              +--------+--------+
              |                 |
              v                 v
        +-----------+      +-----------+
        | MongoDB   |      |  Neo4j    |
        | Atlas     |      | Sandbox   |
        |           |      |           |
        | movies    |      | Person    |
        |           |      | Movie     |
        +-----------+      | REVIEWED  |
                           +-----------+
```

MongoDB Atlas et Neo4j Sandbox sont des services distants. Seul le backend FastAPI est conteneurisé avec Docker.

### Organisation du code

```text
nosql-movies-project/
│
├── main.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── routers/
│   ├── __init__.py
│   ├── movies.py
│   ├── reviews.py
│   └── comparison.py
│
├── services/
│   ├── __init__.py
│   ├── mongo_service.py
│   ├── neo4j_service.py
│   └── comparison_service.py
│
├── scripts/
├── tests/
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
│
└── README.md
```

### Rôle des principaux fichiers

- `main.py` : initialise FastAPI et enregistre les routeurs.
- `database.py` : centralise les connexions aux deux bases.
- `routers/` : expose les fonctionnalités sous forme de routes HTTP.
- `services/` : contient les traitements métier et les requêtes aux bases.
- `requirements.txt` : liste les dépendances Python.
- `.env.example` : présente les variables d'environnement nécessaires.
- `Dockerfile` : décrit la construction de l'image Docker.
- `docker-compose.yml` : configure et lance le conteneur de l'API.

## 3. Bases de données

### MongoDB Atlas

- Base : `sample_mflix`
- Collection : `movies`
- Nombre de documents vérifié : 21 349.

MongoDB stocke les informations des films sous forme de documents BSON.

Les opérations réalisées comprennent :
- La consultation des films.
- La recherche par titre et par acteur.
- La modification des informations d'un film.

### Neo4j Sandbox

Les principaux labels identifiés sont :

- `Person`
- `Movie`

Les relations présentes dans l'instance explorée sont :

- `ACTED_IN`
- `DIRECTED`
- `PRODUCED`
- `WROTE`
- `FOLLOWS`
- `REVIEWED`

La relation `REVIEWED` est utilisée pour les fonctionnalités relatives aux évaluations.

Elle relie une personne à un film et contient notamment :
- `rating` : note attribuée.
- `summary` : commentaire associé à l'évaluation.

Représentation simplifiée :

```cypher
(Person)-[REVIEWED]->(Movie)
```

## 4. Fonctionnalités de l'API

L'API expose six endpoints métier.

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/movies/` | Liste les films |
| GET | `/movies/search` | Recherche par titre ou acteur |
| PATCH | `/movies/{title}` | Modifie un film |
| GET | `/movies/common/count` | Compte les films communs aux deux bases |
| GET | `/reviews/movie/{title}` | Liste les personnes ayant évalué un film |
| GET | `/reviews/user/{name}` | Liste les films évalués par une personne |

### 4.1 Lister les films

**Endpoint :** `GET /movies/`

Récupère une liste de films depuis MongoDB.

Paramètres facultatifs :
- `skip` : nombre de résultats à ignorer.
- `limit` : nombre maximal de résultats (100 maximum).

Exemple :

```http
GET /movies/?skip=0&limit=20
```

### 4.2 Rechercher un film ou un acteur

**Endpoint :** `GET /movies/search`

Paramètre obligatoire :
- `q` : titre du film ou nom de l'acteur.

Exemples :

```http
GET /movies/search?q=titanic
```

```http
GET /movies/search?q=tom%20hanks
```

La recherche est insensible à la casse.

### 4.3 Modifier un film

**Endpoint :** `PATCH /movies/{title}`

Permet de modifier les informations d'un film identifié par son titre.

Paramètre facultatif :
- `year` : permet de distinguer plusieurs films portant le même titre.

Exemple :

```http
PATCH /movies/Titanic?year=1997
```

Corps JSON :

```json
{
    "runtime": 194,
    "genres": ["Drama", "Romance"],
    "plot": "Description du film"
}
```

Les champs modifiables sont :
- `runtime`
- `genres`
- `plot`

L'API gère notamment les cas où aucun film ne correspond au titre ou lorsque plusieurs films portent le même titre sans année précisée.

### 4.4 Compter les films communs

**Endpoint :** `GET /movies/common/count`

Cette fonctionnalité interroge les deux bases de données, normalise les titres et identifie les films présents dans MongoDB et Neo4j.

Exemple de résultat obtenu lors des tests :

```json
{
    "mongo_movies_count": 19739,
    "neo4j_movies_count": 38,
    "common_movies_count": 32,
    "common_movies": [
        "Cloud Atlas",
        "Jerry Maguire",
        "The Da Vinci Code"
    ]
}
```

La comparaison repose sur les titres normalisés. Le nombre de films MongoDB affiché ici correspond aux titres distincts retenus pour la comparaison, et non au nombre total de documents de la collection.

### 4.5 Lister les personnes ayant évalué un film

**Endpoint :** `GET /reviews/movie/{title}`

Récupère les personnes ayant évalué un film dans Neo4j, avec leurs notes et commentaires.

Exemple :

```http
GET /reviews/movie/The%20Da%20Vinci%20Code
```

### 4.6 Consulter les films évalués par une personne

**Endpoint :** `GET /reviews/user/{name}`

Retourne :
- Le nom de la personne.
- Le nombre de films évalués.
- Les titres des films.
- Les notes et commentaires associés.

Exemple :

```http
GET /reviews/user/Jessica%20Thompson
```

## 5. Installation et configuration

### 5.1 Prérequis

Pour exécuter le projet, il faut disposer de :

- Git.
- Python 3.12 ou une version compatible avec les dépendances.
- Docker Desktop et Docker Compose (pour le lancement avec Docker).
- Un accès à MongoDB Atlas.
- Une instance Neo4j Sandbox active.

### 5.2 Récupération du projet

Cloner le dépôt GitHub :

```bash
git clone https://github.com/DiarraMaim01/nosql-movies-project.git
```

Accéder au dossier :

```bash
cd nosql-movies-project
```

### 5.3 Configuration des variables d'environnement

À la racine du projet, créer un fichier `.env` à partir du fichier `.env.example`.

Sous Windows PowerShell :

```powershell
Copy-Item .env.example .env
```

Renseigner dans le fichier `.env` les informations de connexion fournies pour les instances MongoDB Atlas et Neo4j Sandbox :

```env
MONGODB_URL=your_mongodb_connection_string
MONGODB_DATABASE=sample_mflix

NEO4J_HTTP_URL=your_neo4j_http_endpoint
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_neo4j_password
```

Les valeurs sont à remplacer par les informations réelles de connexion. Ne pas conserver les valeurs fictives de l'exemple.

**Important :**
- Le fichier `.env` ne doit jamais être publié sur GitHub.
- Le fichier `.env.example` ne doit contenir aucun mot de passe réel.
- L'adresse IP de la machine doit être autorisée dans MongoDB Atlas.
- L'instance Neo4j Sandbox doit être active et accessible.
- Les identifiants doivent être valides pour les deux bases de données.

## 6. Lancement de l'application

Deux méthodes sont possibles. **Pour une première prise en main et pour faciliter l'évaluation du projet, le lancement avec Docker est recommandé.**

### Méthode 1 : lancement avec Docker (recommandé)

Docker permet de lancer le backend et ses dépendances Python dans un conteneur, sans avoir à installer manuellement les bibliothèques sur la machine.

Depuis la racine du projet, après avoir configuré le fichier `.env`, exécuter :

```bash
docker compose up --build
```

Cette commande construit l'image si nécessaire et démarre le conteneur de l'API.

Lorsque le message suivant apparaît dans le terminal :

```text
Uvicorn running on http://0.0.0.0:8000
```

cela signifie que le serveur écoute sur le port 8000 dans le conteneur.

**Pour accéder à l'application depuis le navigateur de l'ordinateur, utiliser les adresses suivantes :**

- **Documentation interactive Swagger :** http://localhost:8000/docs
- **Page d'accueil de l'API :** http://localhost:8000/

Il ne faut pas saisir `0.0.0.0:8000` dans le navigateur. Cette adresse correspond à l'interface d'écoute du serveur, et non à l'adresse d'accès à utiliser depuis la machine hôte.

Pour arrêter le conteneur :

```bash
docker compose down
```

Pour relancer l'application après un arrêt :

```bash
docker compose up
```

Pour reconstruire l'image après une modification des dépendances ou du Dockerfile :

```bash
docker compose up --build
```

**Remarque :** Docker Compose démarre uniquement le backend FastAPI. MongoDB Atlas et Neo4j Sandbox restent des services distants ; ils ne sont pas démarrés par Docker.

### Méthode 2 : lancement direct avec Python

Il est également possible de lancer l'API sans Docker.

Créer un environnement virtuel :

```bash
python -m venv .venv
```

Activer l'environnement sous Windows PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

Sous Linux ou macOS :

```bash
source .venv/bin/activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

Lancer l'application :

```bash
python -m uvicorn main:app --reload
```

**Pour accéder à l'application depuis le navigateur :**

- Documentation interactive Swagger : http://localhost:8000/docs
- Page d'accueil de l'API : http://localhost:8000/

Pour arrêter le serveur, utiliser `CTRL + C` dans le terminal.

## 7. Tester l'API

La documentation Swagger permet d'exécuter directement les six endpoints, sans avoir besoin d'un outil supplémentaire.

**Adresse de la documentation :**

http://localhost:8000/docs

Après avoir ouvert cette adresse :

1. Développer la catégorie correspondant à la fonctionnalité souhaitée.
2. Cliquer sur **Try it out**.
3. Renseigner les paramètres nécessaires.
4. Cliquer sur **Execute**.
5. Consulter le code HTTP et le résultat retourné.

### Exemples de tests réalisés

| Fonctionnalité | Valeur de test | Résultat observé |
|---|---|---|
| Liste des films | `GET /movies/` | Liste de films récupérée |
| Recherche | `q=titanic` | Résultats trouvés |
| Modification | `Titanic`, année 1997 | Document modifié |
| Avis d'un film | `The Da Vinci Code` | 2 personnes |
| Avis d'un utilisateur | `Jessica Thompson` | 6 films |
| Comparaison | `GET /movies/common/count` | 32 titres communs lors du test du service |

Les résultats peuvent varier si les données des bases ou les instances distantes évoluent.

## 8. Gestion des erreurs

L'API utilise des codes HTTP adaptés aux situations rencontrées :

| Code | Signification |
|---|---|
| 200 | Requête exécutée avec succès |
| 400 | Requête incorrecte ou aucune modification fournie |
| 404 | Film ou utilisateur introuvable, ou aucun avis trouvé |
| 409 | Plusieurs films portent le même titre et l'année est nécessaire |
| 422 | Paramètres ou données invalides |
| 500 | Erreur interne du serveur |

## 9. Sécurité

Les identifiants de connexion sont stockés dans le fichier `.env` et chargés par l'application.

Le fichier `.env` doit être exclu de Git grâce au `.gitignore`.

Ne jamais publier :
- Les mots de passe.
- Les chaînes de connexion contenant des identifiants.
- Les clés ou autres informations confidentielles.

Le fichier `.env.example` permet de connaître les variables nécessaires sans exposer les identifiants réels.

## 10. État d'avancement

Les six fonctionnalités métier ont été développées. Les services MongoDB, Neo4j et de comparaison ont été testés directement en Python. Les six routes métier sont intégrées dans Swagger.

Les tests manuels réalisés ont notamment confirmé :
- La connexion aux deux bases.
- La récupération et la recherche des films.
- La modification d'un film.
- La récupération des évaluations dans Neo4j.
- L'identification de 32 titres communs lors du test du service de comparaison.

La validation finale de l'ensemble des routes, du lancement Docker et des tests automatisés reste à effectuer.

## 11. Dépôt GitHub

Projet :

https://github.com/DiarraMaim01/nosql-movies-project

Branche de développement et d'intégration : `dev`.

## 12. Conclusion

Ce projet met en œuvre deux approches complémentaires du stockage NoSQL.

MongoDB permet de gérer les informations des films sous forme de documents, tandis que Neo4j permet d'exploiter les relations entre les personnes, les films et les évaluations.

L'API FastAPI centralise l'accès à ces deux sources de données et propose une interface REST documentée et testable avec Swagger.

La conteneurisation du backend avec Docker facilite son exécution et son utilisation dans un environnement reproductible.