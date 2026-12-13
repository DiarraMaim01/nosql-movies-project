import os
import requests

from dotenv import load_dotenv
from pymongo import MongoClient
from requests.auth import HTTPBasicAuth


load_dotenv()


# CONFIGURATION MONGODB
MONGODB_URL = os.getenv("MONGODB_URL")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE")


# CONFIGURATION NEO4J
NEO4J_HTTP_URL = os.getenv("NEO4J_HTTP_URL")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")


# CONNEXION MONGODB
def connect_mongodb():
    """Établit et vérifie la connexion à MongoDB."""

    if not MONGODB_URL or not MONGODB_DATABASE:
        raise ValueError(
            "Configuration MongoDB manquante dans .env"
        )

    client = MongoClient(
        MONGODB_URL,
        serverSelectionTimeoutMS=10000
    )

    try:
        client.admin.command("ping")
        db = client[MONGODB_DATABASE]

        print("Connexion MongoDB réussie !")

        return client, db

    except Exception:
        client.close()
        raise


# CONNEXION NEO4J
def execute_neo4j_query(cypher, parameters=None):
    """Exécute une requête Cypher via HTTP."""

    if not all([
        NEO4J_HTTP_URL,
        NEO4J_USERNAME,
        NEO4J_PASSWORD
    ]):
        raise ValueError(
            "Configuration Neo4j manquante dans .env"
        )

    response = requests.post(
        NEO4J_HTTP_URL,
        auth=HTTPBasicAuth(
            NEO4J_USERNAME,
            NEO4J_PASSWORD
        ),
        json={
            "statements": [
                {
                    "statement": cypher,
                    "parameters": parameters or {}
                }
            ]
        },
        headers={"Accept": "application/json"},
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if result.get("errors"):
        raise RuntimeError(
            f"Erreur Neo4j : {result['errors']}"
        )

    results = result.get("results", [])

    if not results:
        raise RuntimeError(
            "Neo4j n'a retourné aucun résultat."
        )

    return results[0]


# TEST DES CONNEXIONS
def test_connections():
    """Vérifie les connexions aux deux bases."""

    mongo_client = None

    try:
        mongo_client, mongo_db = connect_mongodb()

        print("Base MongoDB :", mongo_db.name)

        total_movies = mongo_db["movies"].count_documents({})

        print("Nombre de films :", total_movies)

        neo4j_result = execute_neo4j_query(
            "RETURN 1 AS test"
        )

        neo4j_value = neo4j_result["data"][0]["row"][0]

        print("Connexion Neo4j réussie !")
        print("Résultat Neo4j :", neo4j_value)

    finally:
        if mongo_client is not None:
            mongo_client.close()
            print("Connexion MongoDB fermée.")


if __name__ == "__main__":
    test_connections()
