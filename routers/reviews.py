
from fastapi import APIRouter, HTTPException, Query

from services.neo4j_service import (
    get_movie_reviewers,
    get_user_reviews
)

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)


@router.get("/movie/{title}")
def movie_reviewers(title: str):
    """Liste les personnes ayant évalué un film."""
    result = get_movie_reviewers(title)

    if result["total_reviewers"] == 0:
        raise HTTPException(
            status_code=404,
            detail="Aucun avis trouvé pour ce film."
        )

    return result


@router.get("/user/{name}")
def user_reviews(name: str):
    """Retourne les films évalués par une personne."""
    result = get_user_reviews(name)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Utilisateur introuvable ou aucun avis trouvé."
        )

    return result
