
from fastapi import APIRouter

from services.comparison_service import get_common_movies

router = APIRouter(
    prefix="/movies",
    tags=["Comparison"]
)


@router.get("/common/count")
def common_movies():
    """Compte les films communs entre MongoDB et Neo4j."""
    return get_common_movies()
