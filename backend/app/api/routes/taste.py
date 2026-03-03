import logging
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from ...database import get_db, SessionLocal
from ...api.deps import get_current_user_id
from ...services.analysis import AnalysisService
from ...schemas.analysis import AnalysisSnapshotRead
from typing import Optional
import uuid

router = APIRouter(prefix="/taste", tags=["taste"])
logger = logging.getLogger(__name__)


def _run_pipeline_in_background(user_id: uuid.UUID) -> None:
    """Run the analysis pipeline with its own DB session (safe after response returns)."""
    db = SessionLocal()
    try:
        from ...ml.pipeline import run_analysis_pipeline
        run_analysis_pipeline(user_id, db)
    except Exception as e:
        logger.error("Background pipeline failed for user %s: %s", user_id, e)
    finally:
        db.close()


@router.get("/", response_model=Optional[AnalysisSnapshotRead])
def get_taste_analysis(
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = AnalysisService(db)
    return service.get_latest(user_id)


@router.post("/generate")
def generate_analysis(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    """
    Trigger the analysis pipeline. Returns immediately; pipeline runs in background.
    The frontend should poll GET /taste/ until is_stale is false.
    """
    background_tasks.add_task(_run_pipeline_in_background, user_id)
    return {"status": "running"}
