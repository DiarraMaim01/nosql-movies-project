
import os
import requests

from dotenv import load_dotenv
from pymongo import MongoClient
from requests.auth import HTTPBasicAuth

load_dotenv()

# =========================
# CONFIGURATION MONGODB
# =========================

MONGODB_URL = os.getenv("MONGODB_URL")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE")

# =========================
# CONFIGURATION NEO4J
# =========================

NEO4J_HTTP_URL = os.getenv("NEO4J_HTTP_URL")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")


# =========================
# CONNEXION MONGODB
# =========================

def connect_mongodb():
    if not MONGODB_URL or not MONGODB_DATABASE:
        raise ValueError("Configuration MongoDB manquante dans .env")

    client = MongoClient(
        MONGODB_URL,
        serverSelectionTimeoutMS=10000
    )

    client.admin.command("ping")

    db = client[MONGODB_DATABASE]

    print("Connexion MongoDB réussie !")

    return client, db


# =========================
# CONNEXION NEO4J
# =========================

def execute_neo4j_query(cypher, parameters=None):
    if not all([
        NEO4J_HTTP_URL,
        NEO4J_USERNAME,
        NEO4J_PASSWORD
    ]):
        raise ValueError("Configuration Neo4j manquante dans .env")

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
        raise RuntimeError(result["errors"])

    return result["results"][0]


# =========================
# TEST DES CONNEXIONS
# =========================

def test_connections():
    mongo_client, mongo_db = connect_mongodb()

    print("Base MongoDB :", mongo_db.name)
    print("Nombre de films :", mongo_db["movies"].count_documents({}))

    neo4j_result = execute_neo4j_query(
        "RETURN 1 AS test"
    )

    print("Connexion Neo4j réussie !")
    print("Résultat Neo4j :", neo4j_result["data"][0]["row"][0])

    mongo_client.close()


if __name__ == "__main__":
    test_connections()
