from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from ...database import get_db
from ...api.deps import get_current_user_id
from ...services.diary import DiaryService
from ...schemas.diary import (
    DiaryEntryCreate, DiaryEntryUpdate, DiaryEntryRead,
    DiaryEntryWithFilm, TagRead, LifeChapterCreate, LifeChapterRead,
)
from .taste import _run_pipeline_in_background
import uuid

router = APIRouter(prefix="/diary", tags=["diary"])


@router.post("/", response_model=DiaryEntryRead, status_code=201)
def create_entry(
    body: DiaryEntryCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = DiaryService(db)
    entry = service.create_entry(user_id, body)
    # Auto-refresh analysis after any new entry
    background_tasks.add_task(_run_pipeline_in_background, user_id)
    return entry


@router.get("/", response_model=list[DiaryEntryWithFilm])
def list_entries(
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = DiaryService(db)
    return service.list_recent(user_id)


@router.get("/tags", response_model=list[TagRead])
def list_tags(
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = DiaryService(db)
    return service.get_tags(user_id)


@router.get("/chapters", response_model=list[LifeChapterRead])
def list_life_chapters(
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = DiaryService(db)
    return service.get_life_chapters(user_id)


@router.post("/chapters", response_model=LifeChapterRead, status_code=201)
def create_life_chapter(
    body: LifeChapterCreate,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    from ...models.life_chapter import LifeChapter
    chapter = LifeChapter(user_id=user_id, **body.model_dump())
    db.add(chapter)
    db.commit()
    db.refresh(chapter)
    return LifeChapterRead(id=chapter.id, name=chapter.name, start_date=chapter.start_date, end_date=chapter.end_date)


@router.get("/{entry_id}", response_model=DiaryEntryWithFilm)
def get_entry(
    entry_id: uuid.UUID,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = DiaryService(db)
    return service.get_entry(entry_id, user_id)


@router.put("/{entry_id}", response_model=DiaryEntryRead)
def update_entry(
    entry_id: uuid.UUID,
    body: DiaryEntryUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = DiaryService(db)
    entry = service.update_entry(entry_id, user_id, body)
    background_tasks.add_task(_run_pipeline_in_background, user_id)
    return entry


@router.delete("/{entry_id}", status_code=204)
def delete_entry(
    entry_id: uuid.UUID,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = DiaryService(db)
    service.delete_entry(entry_id, user_id)
