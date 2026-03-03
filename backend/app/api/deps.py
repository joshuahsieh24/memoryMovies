import uuid
from sqlalchemy.orm import Session
from fastapi import Depends
from ..database import get_db
from ..config import get_settings

settings = get_settings()


def get_current_user_id(db: Session = Depends(get_db)) -> uuid.UUID:
    """
    Single-user demo: return the demo user, creating if absent.
    In a production app this would validate a JWT.
    """
    from ..models.user import User
    from sqlalchemy import select

    user_id = settings.demo_user_uuid
    user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if not user:
        user = User(id=user_id, email="demo@still.local", display_name="Demo")
        db.add(user)
        db.commit()
    return user_id
