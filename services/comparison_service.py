
from database import connect_mongodb, execute_neo4j_query


def normalize_title(title):
    """Normalise un titre pour faciliter la comparaison."""
    if not isinstance(title, str):
        return ""

    return " ".join(title.strip().lower().split())


def get_common_movies():
    """
    Compare les films présents dans MongoDB et Neo4j.
    Retourne le nombre de films communs et leurs titres.
    """

    mongo_client, mongo_db = connect_mongodb()

    try:
        mongo_titles = set()

        movies = mongo_db["movies"].find(
            {"title": {"$exists": True, "$ne": None}},
            {"title": 1}
        )

        for movie in movies:
            title = normalize_title(movie.get("title"))

            if title:
                mongo_titles.add(title)

    finally:
        mongo_client.close()

    query = """
    MATCH (m:Movie)
    WHERE m.title IS NOT NULL
    RETURN DISTINCT m.title AS title
    """

    result = execute_neo4j_query(query)

    neo4j_titles = {
        normalize_title(item["row"][0])
        for item in result.get("data", [])
        if item.get("row") and normalize_title(item["row"][0])
    }

    common_titles = mongo_titles & neo4j_titles

    common_movies = sorted(common_titles)

    return {
        "mongo_movies_count": len(mongo_titles),
        "neo4j_movies_count": len(neo4j_titles),
        "common_movies_count": len(common_movies),
        "common_movies": common_movies
    }
