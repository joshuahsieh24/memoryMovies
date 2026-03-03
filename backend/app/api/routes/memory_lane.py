from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ...database import get_db
from ...api.deps import get_current_user_id
from ...services.memory_lane import MemoryLaneService
from ...schemas.analysis import MemoryLaneRead
import uuid

router = APIRouter(prefix="/memory-lane", tags=["memory-lane"])


@router.get("/", response_model=MemoryLaneRead)
def get_memory_lane(
    db: Session = Depends(get_db),
    user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = MemoryLaneService(db)
    return service.get_memory_lane(user_id)
