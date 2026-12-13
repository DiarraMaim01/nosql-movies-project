from unittest.mock import patch
from services.mongo_service import DuplicateMovieError


@patch("routers.movies.get_movies")
def test_list_movies(mock_get_movies, client):
    mock_get_movies.return_value = {
        "total": 1,
        "skip": 0,
        "limit": 20,
        "movies": [{"title": "Titanic", "year": 1997}]
    }

    response = client.get("/movies/")

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_list_movies_invalid_limit(client):
    response = client.get("/movies/?limit=200")
    assert response.status_code == 422


@patch("routers.movies.search_movies")
def test_search_movies(mock_search, client):
    mock_search.return_value = {
        "search": "Titanic",
        "total": 1,
        "skip": 0,
        "limit": 20,
        "movies": [{"title": "Titanic"}]
    }

    response = client.get("/movies/search?q=Titanic")
    assert response.status_code == 200


def test_search_movies_empty_query(client):
    response = client.get("/movies/search?q=")
    assert response.status_code == 422


@patch("routers.movies.update_movie")
def test_update_movie_success(mock_update, client):
    mock_update.return_value = {
        "_id": "123",
        "title": "Titanic",
        "runtime": 194
    }

    response = client.patch(
        "/movies/Titanic?year=1997",
        json={"runtime": 194}
    )

    assert response.status_code == 200
    assert response.json()["movie"]["runtime"] == 194


@patch("routers.movies.update_movie")
def test_update_movie_not_found(mock_update, client):
    mock_update.return_value = None

    response = client.patch(
        "/movies/Unknown",
        json={"runtime": 120}
    )

    assert response.status_code == 404


@patch("routers.movies.update_movie")
def test_update_movie_duplicate(mock_update, client):
    mock_update.side_effect = DuplicateMovieError(
        "Plusieurs films portent ce titre."
    )

    response = client.patch(
        "/movies/Titanic",
        json={"runtime": 120}
    )

    assert response.status_code == 409


def test_update_movie_empty_body(client):
    response = client.patch("/movies/Titanic", json={})
    assert response.status_code == 400


def test_update_movie_invalid_runtime(client):
    response = client.patch(
        "/movies/Titanic",
        json={"runtime": -10}
    )

    assert response.status_code == 422
