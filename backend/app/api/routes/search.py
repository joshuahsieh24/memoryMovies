from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ...database import get_db
from ...api.deps import get_current_user_id
from ...services.film import FilmService
from ...schemas.film import FilmSearchResult, SemanticSearchResult, SemanticIndexStats
import uuid

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/movies", response_model=list[FilmSearchResult])
async def search_movies(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = FilmService(db)
    return await service.search_tmdb(q, page=page, user_id=user_id)


@router.get("/semantic", response_model=list[SemanticSearchResult])
def search_semantic(
    q: str = Query(..., min_length=1, max_length=500),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    """Describe a film in plain language; ranked from the local pgvector index."""
    query = q.strip()
    if not query:
        raise HTTPException(status_code=422, detail="q must not be blank")
    service = FilmService(db)
    return service.search_semantic(query, limit=limit, user_id=user_id)


@router.get("/semantic/stats", response_model=SemanticIndexStats)
def semantic_index_stats(db: Session = Depends(get_db)):
    return FilmService(db).semantic_index_stats()
