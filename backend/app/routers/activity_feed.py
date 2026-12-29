from fastapi import APIRouter,Depends,Query
from sqlalchemy import select,desc
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Activity
router=APIRouter(tags=["Activity"])
@router.get("/api/activity/search")
def activity_search(q:str|None=None,action:str|None=None,actor:str|None=None,limit:int=Query(50,ge=1,le=200),db:Session=Depends(get_db)):
 stmt=select(Activity)
 if action: stmt=stmt.where(Activity.action==action)
 if actor: stmt=stmt.where(Activity.actor.ilike(f"%{actor.strip()}%"))
 if q: stmt=stmt.where(Activity.details.ilike(f"%{q.strip()}%"))
 rows=db.scalars(stmt.order_by(desc(Activity.created_at)).limit(limit)).all()
 return [{"id":r.id,"record_id":r.record_id,"actor":r.actor,"action":r.action,"details":r.details,"created_at":r.created_at.isoformat()} for r in rows]
