from fastapi import APIRouter,Depends
from sqlalchemy import select,func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Notification
router=APIRouter(tags=["Notifications"])
@router.get("/api/notifications/summary")
def summary(db:Session=Depends(get_db)):
 total=db.scalar(select(func.count()).select_from(Notification)) or 0; unread=db.scalar(select(func.count()).select_from(Notification).where(Notification.read==False)) or 0
 return {"total":total,"unread":unread,"read":total-unread}
