
from fastapi import FastAPI

from routers import movies, reviews, comparison


app = FastAPI(
    title="NoSQL Movies API",
    description=(
        "API de gestion et d'analyse de films "
        "avec MongoDB et Neo4j"
    ),
    version="1.0.0"
)


# Intégration des routeurs
app.include_router(movies.router)
app.include_router(reviews.router)
app.include_router(comparison.router)


@app.get("/", tags=["Home"])
def home():
    return {
        "message": "Bienvenue sur NoSQL Movies API",
        "status": "Application en fonctionnement",
        "version": "1.0.0",
        "databases": ["MongoDB", "Neo4j"],
        "documentation": "/docs"
    }
