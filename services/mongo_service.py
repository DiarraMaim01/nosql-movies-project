
import re

from pymongo import ReturnDocument

from database import connect_mongodb


class DuplicateMovieError(Exception):
    """Erreur lorsqu'un titre correspond à plusieurs films."""
    pass


def get_movies(skip: int = 0, limit: int = 20):
    """Récupère une liste de films depuis MongoDB."""

    mongo_client, mongo_db = connect_mongodb()

    try:
        collection = mongo_db["movies"]

        total = collection.count_documents({})

        movies = list(
            collection.find(
                {},
                {
                    "title": 1,
                    "year": 1,
                    "genres": 1,
                    "runtime": 1
                }
            )
            .sort("title", 1)
            .skip(skip)
            .limit(limit)
        )

        for movie in movies:
            movie["_id"] = str(movie["_id"])

        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "movies": movies
        }

    finally:
        mongo_client.close()


def search_movies(search: str, skip: int = 0, limit: int = 20):
    """Recherche des films par titre ou nom d'acteur."""

    mongo_client, mongo_db = connect_mongodb()

    try:
        collection = mongo_db["movies"]

        search_pattern = re.escape(search.strip())

        search_filter = {
            "$or": [
                {
                    "title": {
                        "$regex": search_pattern,
                        "$options": "i"
                    }
                },
                {
                    "cast": {
                        "$regex": search_pattern,
                        "$options": "i"
                    }
                }
            ]
        }

        total = collection.count_documents(search_filter)

        movies = list(
            collection.find(
                search_filter,
                {
                    "title": 1,
                    "year": 1,
                    "genres": 1,
                    "cast": 1
                }
            )
            .sort("title", 1)
            .skip(skip)
            .limit(limit)
        )

        for movie in movies:
            movie["_id"] = str(movie["_id"])

        return {
            "search": search,
            "total": total,
            "skip": skip,
            "limit": limit,
            "movies": movies
        }

    finally:
        mongo_client.close()


def update_movie(title: str, updates: dict, year: int | None = None):
    """Modifie un film identifié par son titre et éventuellement son année."""

    mongo_client, mongo_db = connect_mongodb()

    try:
        collection = mongo_db["movies"]

        movie_filter = {
            "title": {
                "$regex": f"^{re.escape(title.strip())}$",
                "$options": "i"
            }
        }

        if year is not None:
            movie_filter["year"] = year

        matching_count = collection.count_documents(movie_filter)

        if matching_count == 0:
            return None

        if matching_count > 1:
            raise DuplicateMovieError(
                "Plusieurs films portent ce titre. "
                "Veuillez préciser l'année du film."
            )

        updated_movie = collection.find_one_and_update(
            movie_filter,
            {"$set": updates},
            return_document=ReturnDocument.AFTER
        )

        if updated_movie:
            updated_movie["_id"] = str(updated_movie["_id"])

        return updated_movie

    finally:
        mongo_client.close()
