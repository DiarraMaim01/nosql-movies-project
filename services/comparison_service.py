
from database import connect_mongodb, execute_neo4j_query


def normalize_title(title):
    """Normalise un titre pour faciliter la comparaison."""
    if not title:
        return ""

    return " ".join(title.strip().lower().split())


def get_common_movies():
    """
    Compare les films présents dans MongoDB et Neo4j.
    Retourne le nombre de films communs et leurs titres.
    """

    # 1. Récupération des titres MongoDB
    mongo_client, mongo_db = connect_mongodb()

    try:
        mongo_titles = {
            normalize_title(movie["title"]): movie["title"]
            for movie in mongo_db["movies"].find(
                {"title": {"$exists": True, "$ne": None}},
                {"title": 1}
            )
        }
    finally:
        mongo_client.close()

    # 2. Récupération des titres Neo4j
    query = """
    MATCH (m:Movie)
    WHERE m.title IS NOT NULL
    RETURN DISTINCT m.title AS title
    """

    result = execute_neo4j_query(query)

    neo4j_titles = {
        normalize_title(item["row"][0])
        for item in result["data"]
    }

    # 3. Comparaison des deux bases
    common_titles = set(mongo_titles.keys()) & neo4j_titles

    # 4. Préparation du résultat
    common_movies = sorted(
        mongo_titles[title]
        for title in common_titles
    )

    return {
        "mongo_movies_count": len(mongo_titles),
        "neo4j_movies_count": len(neo4j_titles),
        "common_movies_count": len(common_movies),
        "common_movies": common_movies
    }
