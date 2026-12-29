from fastapi import APIRouter,Depends
from sqlalchemy import select,func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Activity
router=APIRouter(tags=["Audit"])
@router.get("/api/reports/activity-by-actor")
def activity_by_actor(db:Session=Depends(get_db)):
 rows=db.execute(select(Activity.actor,func.count(Activity.id)).group_by(Activity.actor).order_by(func.count(Activity.id).desc())).all()
 return {"total_events":sum(count for _,count in rows),"actors":[{"actor":actor,"events":count} for actor,count in rows]}
