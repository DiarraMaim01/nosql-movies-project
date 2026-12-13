
from unittest.mock import patch


@patch("routers.reviews.get_movie_reviewers")
def test_get_movie_reviewers_success(mock_reviewers, client):
    mock_reviewers.return_value = {
        "total_reviewers": 1,
        "reviewers": [
            {
                "user": "Jessica Thompson",
                "movie": "The Da Vinci Code",
                "released": 2006,
                "rating": 5,
                "summary": "Excellent movie"
            }
        ]
    }

    response = client.get(
        "/reviews/movie/The%20Da%20Vinci%20Code"
    )

    assert response.status_code == 200
    assert response.json()["total_reviewers"] == 1
    assert response.json()["reviewers"][0]["user"] == "Jessica Thompson"


@patch("routers.reviews.get_movie_reviewers")
def test_get_movie_reviewers_not_found(mock_reviewers, client):
    mock_reviewers.return_value = {
        "total_reviewers": 0,
        "reviewers": []
    }

    response = client.get("/reviews/movie/Unknown")

    assert response.status_code == 404
    assert response.json()["detail"] == "Aucun avis trouvé pour ce film."


@patch("routers.reviews.get_user_reviews")
def test_get_user_reviews_success(mock_reviews, client):
    mock_reviews.return_value = {
        "user": "Jessica Thompson",
        "total_movies": 1,
        "movies": [
            {
                "title": "Titanic",
                "released": 1997,
                "rating": 5,
                "summary": "Excellent movie"
            }
        ]
    }

    response = client.get(
        "/reviews/user/Jessica%20Thompson"
    )

    assert response.status_code == 200
    assert response.json()["user"] == "Jessica Thompson"
    assert response.json()["total_movies"] == 1
    assert response.json()["movies"][0]["title"] == "Titanic"


@patch("routers.reviews.get_user_reviews")
def test_get_user_reviews_not_found(mock_reviews, client):
    mock_reviews.return_value = None

    response = client.get("/reviews/user/Unknown")

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Utilisateur introuvable ou aucun avis trouvé."
    )
