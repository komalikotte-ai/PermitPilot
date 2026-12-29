from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Work queues"])
@router.get("/api/queues/priority")
def priority_queue(db:Session=Depends(get_db)):
 rank={"Critical":0,"High":1,"Normal":2,"Low":3}
 rows=db.scalars(select(Record).where(Record.archived==False)).all()
 rows=[r for r in rows if r.status not in ("Approved","Rejected","Closed")]
 rows.sort(key=lambda r:(rank.get(r.priority,9),r.due_date or "9999",r.id))
 return [{"id":r.id,"code":r.code,"name":r.name,"owner":r.owner,"priority":r.priority,"status":r.status,"due_date":r.due_date} for r in rows]
