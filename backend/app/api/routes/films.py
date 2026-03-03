from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...database import get_db
from ...api.deps import get_current_user_id
from ...services.film import FilmService
from ...services.diary import DiaryService
from ...schemas.film import FilmRead
from ...schemas.diary import DiaryEntryRead
from pydantic import BaseModel
import uuid

router = APIRouter(prefix="/films", tags=["films"])


class SaveFilmRequest(BaseModel):
    tmdb_id: int


@router.post("/", response_model=FilmRead)
async def save_film(
    body: SaveFilmRequest,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = FilmService(db)
    return await service.fetch_and_save(body.tmdb_id, user_id=user_id)


@router.get("/", response_model=list[FilmRead])
def list_archive(
    sort: str = "recently_watched",
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = FilmService(db)
    return service.list_archive(user_id, sort=sort)


@router.get("/{film_id}", response_model=FilmRead)
def get_film(
    film_id: uuid.UUID,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = FilmService(db)
    film = service.get_film_read(film_id, user_id)
    if not film:
        raise HTTPException(status_code=404, detail="Film not found")
    return film


@router.get("/{film_id}/entries", response_model=list[DiaryEntryRead])
def get_film_entries(
    film_id: uuid.UUID,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = DiaryService(db)
    return service.list_for_film(film_id, user_id)
