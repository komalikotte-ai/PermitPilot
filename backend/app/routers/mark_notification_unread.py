from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Notification

router = APIRouter(prefix="/api/notifications", tags=["notifications"])

@router.post("/{notification_id}/unread")
def mark_unread(notification_id: int, db: Session = Depends(get_db)):
    row = db.get(Notification, notification_id)
    if row is None:
        raise HTTPException(404, "Notification not found")
    changed = row.read
    row.read = False
    db.commit()
    return {"success": True, "id": notification_id, "changed": changed}
