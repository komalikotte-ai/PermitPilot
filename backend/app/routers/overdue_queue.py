from datetime import date
from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Queues"])
@router.get("/api/queues/overdue")
def overdue(db:Session=Depends(get_db)):
 today=date.today().isoformat(); rows=db.scalars(select(Record).where(Record.archived==False,Record.due_date.is_not(None),Record.due_date<today).order_by(Record.due_date)).all(); rows=[r for r in rows if r.status not in ("Approved","Rejected","Closed")]
 return {"count":len(rows),"records":[{"id":r.id,"code":r.code,"name":r.name,"owner":r.owner,"due_date":r.due_date,"status":r.status,"priority":r.priority} for r in rows]}
