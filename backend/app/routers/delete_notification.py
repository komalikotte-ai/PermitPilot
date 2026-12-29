from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Notification

router = APIRouter(prefix="/api/notifications", tags=["notifications"])

@router.delete("/{notification_id}")
def delete_notification(notification_id: int, db: Session = Depends(get_db)):
    row = db.get(Notification, notification_id)
    if row is None:
        raise HTTPException(404, "Notification not found")
    db.delete(row)
    db.commit()
    return {"success": True, "id": notification_id}
