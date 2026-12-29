from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Scheduling"])
@router.get("/api/calendar/due-dates")
def due_dates(month:str|None=None,db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False,Record.due_date.is_not(None)).order_by(Record.due_date)).all()
 return [{"id":r.id,"code":r.code,"name":r.name,"due_date":r.due_date,"status":r.status,"priority":r.priority} for r in rows if not month or (r.due_date or "").startswith(month)]
