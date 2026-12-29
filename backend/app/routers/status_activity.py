from fastapi import APIRouter,Depends
from sqlalchemy import select,func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Activity
router=APIRouter(tags=["Analytics"])
@router.get("/api/analytics/activity-actions")
def activity_actions(db:Session=Depends(get_db)):
 rows=db.execute(select(Activity.action,func.count(Activity.id)).group_by(Activity.action).order_by(func.count(Activity.id).desc())).all()
 return {"total_events":sum(count for _,count in rows),"actions":[{"action":action,"count":count} for action,count in rows]}
