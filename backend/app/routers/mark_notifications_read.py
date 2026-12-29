from fastapi import APIRouter, Depends
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Notification

router = APIRouter(tags=["Notifications"])

@router.post("/api/notifications/read-all")
def mark_all_notifications_read(db: Session = Depends(get_db)):
    result = db.execute(
        update(Notification)
        .where(Notification.read.is_(False))
        .values(read=True)
    )
    db.commit()
    return {"updated": result.rowcount or 0}
