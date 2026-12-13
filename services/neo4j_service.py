
from database import execute_neo4j_query


def _format_results(result):
    """Transforme les résultats Neo4j en dictionnaires Python."""
    columns = result["columns"]
    return [
        dict(zip(columns, item["row"]))
        for item in result["data"]
    ]


def get_movie_reviewers(title: str):
    """
    Liste les personnes ayant évalué un film.
    """
    query = """
    MATCH (p:Person)-[r:REVIEWED]->(m:Movie)
    WHERE toLower(m.title) = toLower($title)
    RETURN
        p.name AS user,
        m.title AS movie,
        m.released AS released,
        r.rating AS rating,
        r.summary AS summary
    ORDER BY p.name
    """

    result = execute_neo4j_query(query, {"title": title})
    reviewers = _format_results(result)

    return {
        "movie": title,
        "total_reviewers": len(reviewers),
        "reviewers": reviewers
    }


def get_user_reviews(name: str):
    """
    Retourne une personne, le nombre de films évalués
    et la liste de ses films.
    """
    query = """
    MATCH (p:Person)-[r:REVIEWED]->(m:Movie)
    WHERE toLower(p.name) = toLower($name)
    RETURN
        p.name AS user,
        count(DISTINCT m) AS total_movies,
        collect(DISTINCT {
            title: m.title,
            released: m.released,
            rating: r.rating,
            summary: r.summary
        }) AS movies
    """

    result = execute_neo4j_query(query, {"name": name})
    users = _format_results(result)

    if not users:
        return None

    return users[0]
