from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Notification

router = APIRouter(prefix="/api/notifications", tags=["notifications"])

class BulkDeleteNotifications(BaseModel):
    notification_ids: list[int] = Field(min_length=1, max_length=100)

@router.post("/delete-selected")
def delete_selected(payload: BulkDeleteNotifications, db: Session = Depends(get_db)):
    if len(set(payload.notification_ids)) != len(payload.notification_ids):
        raise HTTPException(400, "Duplicate notification IDs are not allowed")
    rows = [db.get(Notification, item_id) for item_id in payload.notification_ids]
    if any(row is None for row in rows):
        raise HTTPException(404, "One or more notifications were not found")
    for row in rows:
        db.delete(row)
    db.commit()
    return {"deleted": len(rows), "ids": payload.notification_ids}
