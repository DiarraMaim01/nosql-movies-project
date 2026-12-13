# 🎬 NoSQL Movies Project

API REST de gestion et d'analyse de films développée avec **Python, FastAPI, MongoDB et Neo4j**, dans le cadre du module *NoSQL & Modern Data Stack*.

---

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
| Pytest | Tests automatisés |
| Git / GitHub | Gestion de versions et collaboration |

### Architecture générale

```text
                    UTILISATEUR
                         |
                         v
                   API REST / HTTP
                         |
                         v
                    +----------+
                    |  FASTAPI |
                    |  Python  |
                    +----------+
                         |
                +--------+--------+
                |                 |
                v                 v
          +-----------+     +-----------+
          | MongoDB   |     |  Neo4j    |
          | Atlas     |     | Sandbox   |
          |           |     |           |
          | movies    |     | Person    |
          |           |     | Movie     |
          +-----------+     | REVIEWED  |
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
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── README.md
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
│   └── init_neo4j.cypher
│
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_movies.py
    ├── test_reviews.py
    └── test_comparison.py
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
- `scripts/init_neo4j.cypher` : contient les requêtes de vérification des données Neo4j.
- `tests/` : regroupe les tests automatisés de l'API.

## 3. Bases de données

### 3.1 MongoDB Atlas

- Base de données : `sample_mflix`
- Collection : `movies`
- Nombre de documents vérifié : **21 349** lors de l'exploration initiale.

MongoDB stocke les informations des films sous forme de documents BSON.

Les opérations réalisées comprennent :

- La consultation des films.
- La recherche par titre et par acteur.
- La modification des informations d'un film.

Les principales propriétés exploitées comprennent notamment `title`, `year`, `genres`, `runtime`, `cast` et `plot`.

### 3.2 Neo4j Sandbox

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

Les propriétés exploitées par l'API sont :

| Élément | Propriétés |
|---|---|
| Person | `name` |
| Movie | `title`, `released` |
| REVIEWED | `rating`, `summary` |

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

- `skip` : nombre de résultats à ignorer, valeur minimale 0.
- `limit` : nombre maximal de résultats, compris entre 1 et 100.

Exemple :

```http
GET /movies/?skip=0&limit=20
```

La réponse contient le nombre total de documents, les paramètres de pagination et les films récupérés.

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

La recherche est insensible à la casse et porte sur les champs `title` et `cast`.

Les paramètres `skip` et `limit` permettent également de paginer les résultats.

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

L'API gère notamment les situations suivantes :

- Aucun champ à modifier : réponse HTTP 400.
- Film introuvable : réponse HTTP 404.
- Plusieurs films portant le même titre sans année précisée : réponse HTTP 409.
- Paramètres ou données invalides : réponse HTTP 422.

### 4.4 Compter les films communs

**Endpoint :** `GET /movies/common/count`

Cette fonctionnalité interroge les deux bases de données, normalise les titres et identifie les films présents dans MongoDB et Neo4j.

La normalisation permet notamment de neutraliser les différences de majuscules, de minuscules et d'espaces superflus.

Exemple de résultat observé lors d'une exécution précédente :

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

Les valeurs correspondent à une exécution antérieure et peuvent évoluer en fonction des données disponibles.

**Important :** la comparaison repose actuellement sur les titres normalisés, et non sur le couple titre et année. Les films portant exactement le même titre peuvent donc être rapprochés même s'il s'agit de films différents.

Le nombre `19739` correspond aux titres distincts retenus dans la comparaison, et non aux 21 349 documents de la collection MongoDB.

### 4.5 Lister les personnes ayant évalué un film

**Endpoint :** `GET /reviews/movie/{title}`

Récupère les personnes ayant évalué un film dans Neo4j, avec leurs notes et commentaires.

Exemple :

```http
GET /reviews/movie/The%20Da%20Vinci%20Code
```

La réponse contient :

- Le titre du film.
- Le nombre de personnes ayant laissé un avis.
- La liste des personnes, avec leurs notes et commentaires.

Si aucun avis n'est trouvé, l'API renvoie une réponse HTTP 404.

### 4.6 Consulter les films évalués par une personne

**Endpoint :** `GET /reviews/user/{name}`

Retourne :

- Le nom de la personne.
- Le nombre de films évalués.
- Les titres des films.
- Les dates de sortie.
- Les notes et commentaires associés.

Exemple :

```http
GET /reviews/user/Jessica%20Thompson
```

Si l'utilisateur n'existe pas ou ne possède aucun avis, l'API renvoie une réponse HTTP 404.

## 5. Installation et configuration

### 5.1 Prérequis

Pour exécuter le projet, il faut disposer de :

- Git.
- Python 3.12 ou une version compatible avec les dépendances.
- Docker Desktop et Docker Compose pour le lancement avec Docker.
- Un accès à MongoDB Atlas.
- Une instance Neo4j Sandbox active et accessible.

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

Remplacer les valeurs fictives par les informations réelles de connexion.

**Important :**

- Le fichier `.env` ne doit jamais être publié sur GitHub.
- Le fichier `.env.example` ne doit contenir aucun mot de passe réel.
- L'adresse IP de la machine doit être autorisée dans MongoDB Atlas, si une liste d'accès IP est configurée.
- L'instance Neo4j Sandbox doit être active et accessible.
- Les identifiants doivent être valides pour les deux bases de données.

## 6. Initialisation et vérification de Neo4j

Le projet utilise Neo4j Sandbox comme base de données distante.

### 6.1 Accéder à Neo4j Sandbox

1. Créer ou ouvrir une instance Neo4j Sandbox.
2. Récupérer les informations de connexion de l'instance.
3. Renseigner l'URL HTTP, le nom d'utilisateur et le mot de passe dans le fichier `.env`.
4. Vérifier que l'instance est active et accessible.

### 6.2 Vérifier la structure du graphe

Le fichier suivant contient les requêtes Cypher de vérification :

```text
scripts/init_neo4j.cypher
```

Ouvrir Neo4j Browser et exécuter les requêtes de ce fichier.

Elles permettent de vérifier :

- Le nombre de nœuds `Movie`.
- Le nombre de nœuds `Person`.
- Le nombre de relations `REVIEWED`.
- Les propriétés des films.
- Les propriétés des évaluations.

**Attention :** malgré son nom, `init_neo4j.cypher` est actuellement un script de vérification. Il ne crée pas les nœuds et les relations et ne recharge pas le jeu de données.

### 6.3 Reconstituer l'environnement Neo4j

Pour retrouver un environnement exploitable après expiration ou suppression du Sandbox, il faut :

1. Créer une nouvelle instance Neo4j Sandbox.
2. Disposer du jeu de données utilisé lors du développement du projet.
3. Recharger ce jeu de données dans la nouvelle instance en utilisant sa procédure d'importation appropriée.
4. Vérifier les labels, propriétés et relations avec `scripts/init_neo4j.cypher`.
5. Mettre à jour les informations de connexion dans `.env`.

La procédure d'importation dépend du jeu de données source disponible. Le script de vérification ne remplace pas cette étape.

## 7. Lancement de l'application

Deux méthodes sont possibles.

Pour faciliter l'évaluation du projet, le lancement avec Docker est recommandé.

### Méthode 1 : lancement avec Docker

Docker permet de lancer le backend et ses dépendances Python dans un conteneur, sans installer manuellement les bibliothèques sur la machine.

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

**Pour accéder à l'application depuis le navigateur de l'ordinateur, utiliser :**

- Documentation interactive Swagger : http://localhost:8000/docs
- Page d'accueil de l'API : http://localhost:8000/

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

Accès :

- Swagger : http://localhost:8000/docs
- Page d'accueil : http://localhost:8000/

Pour arrêter le serveur, utiliser `CTRL + C` dans le terminal.

## 8. Tests automatisés

Le projet prévoit une suite de tests automatisés avec **Pytest** et le client de test de FastAPI.

Les tests sont organisés dans le dossier :

```text
tests/
├── __init__.py
├── conftest.py
├── test_movies.py
├── test_reviews.py
└── test_comparison.py
```

Les tests couvrent les principales fonctionnalités de l'API :

- Récupération de la liste des films.
- Validation des paramètres de pagination.
- Recherche de films.
- Validation des paramètres de recherche.
- Modification d'un film.
- Gestion des films introuvables et des titres en doublon.
- Consultation des avis par film.
- Consultation des avis par utilisateur.
- Comparaison des films entre MongoDB et Neo4j.

### Exécuter les tests

Depuis la racine du projet, activer l'environnement virtuel puis installer les dépendances :

```bash
pip install -r requirements.txt
```

Lancer l'ensemble des tests :

```bash
pytest -v
```

Pour exécuter uniquement les tests d'une fonctionnalité :

```bash
pytest tests/test_movies.py -v
```

```bash
pytest tests/test_reviews.py -v
```

```bash
pytest tests/test_comparison.py -v
```

Les résultats de ces commandes permettront de vérifier les comportements attendus et les réponses HTTP de l'API.

## 9. Tester l'API avec Swagger

La documentation Swagger permet d'exécuter directement les six endpoints, sans avoir besoin d'un outil supplémentaire.

Adresse :

http://localhost:8000/docs

Après avoir ouvert cette adresse :

1. Développer la catégorie correspondant à la fonctionnalité souhaitée.
2. Cliquer sur **Try it out**.
3. Renseigner les paramètres nécessaires.
4. Cliquer sur **Execute**.
5. Consulter le code HTTP et le résultat retourné.


### Exemples de vérifications manuelles déjà réalisées

| Fonctionnalité | Valeur de test | Résultat observé |
|---|---|---|
| Liste des films | `GET /movies/` | Liste de films récupérée |
| Recherche | `q=titanic` | Résultats trouvés |
| Modification | `Titanic`, année 1997 | Document modifié |
| Avis d'un film | `The Da Vinci Code` | Personnes ayant évalué le film récupérées |
| Avis d'un utilisateur | `Jessica Thompson` | Films évalués récupérés |
| Comparaison | `GET /movies/common/count` | Nombre de films communs calculé |

Les résultats observés dépendent des données présentes dans MongoDB Atlas et Neo4j Sandbox au moment de l'exécution.

---

## 10. État du projet

Le projet comprend les six fonctionnalités décrites, une API documentée avec Swagger, une configuration Docker et une suite de tests automatisés avec Pytest.

Les tests automatisés utilisent des mocks pour simuler les services de données. Ils ne remplacent pas les vérifications manuelles de connexion aux bases MongoDB Atlas et Neo4j Sandbox.
