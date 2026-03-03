from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ...database import get_db
from ...api.deps import get_current_user_id
from ...services.film import FilmService
from ...schemas.film import FilmSearchResult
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
