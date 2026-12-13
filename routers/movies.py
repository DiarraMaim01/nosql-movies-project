
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel, Field

from services.mongo_service import (
    get_movies,
    search_movies,
    update_movie
)


router = APIRouter(
    prefix="/movies",
    tags=["Movies"]
)



class MovieUpdate(BaseModel):
    runtime: int | None = Field(default=None, gt=0)
    genres: list[str] | None = None
    plot: str | None = None


# =========================
# LISTE DES FILMS
# =========================

@router.get("/")
def list_movies(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100)
):
    """
    Liste les films enregistrés dans MongoDB.
    """

    return get_movies(
        skip=skip,
        limit=limit
    )


# =========================
# RECHERCHE DE FILMS
# =========================

@router.get("/search")
def search_movies_route(
    q: str = Query(
        min_length=1,
        description="Titre du film ou nom de l'acteur"
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100)
):
    """
    Recherche un film par son titre ou un acteur.
    """

    return search_movies(
        search=q,
        skip=skip,
        limit=limit
    )


# =========================
# MODIFICATION D'UN FILM
# =========================

@router.patch("/{title}")
def update_movie_route(
    title: str,
    movie: MovieUpdate,
    year: int | None = Query(
        default=None,
        ge=1888,
        description="Année du film à identifier"
    )
):
    """
    Modifie les informations d'un film.
    """

    updates = movie.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="Aucune information à modifier."
        )

    try:
        updated = update_movie(
            title=title,
            updates=updates,
            year=year
        )

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    if updated is None:
        raise HTTPException(
            status_code=404,
            detail="Film introuvable."
        )

    return {
        "message": "Film modifié avec succès.",
        "movie": updated
    }
