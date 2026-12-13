from unittest.mock import patch


@patch("routers.comparison.get_common_movies")
def test_common_movies(mock_common, client):
    mock_common.return_value = {
        "mongo_movies_count": 100,
        "neo4j_movies_count": 38,
        "common_movies_count": 2,
        "common_movies": ["Titanic", "The Da Vinci Code"]
    }

    response = client.get("/movies/common/count")

    assert response.status_code == 200
    assert response.json()["common_movies_count"] == 2
    assert len(response.json()["common_movies"]) == 2
