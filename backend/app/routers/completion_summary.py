from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Analytics"])
@router.get("/api/analytics/completion-summary")
def completion_summary(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False)).all(); total=len(rows); completed=sum(r.status in ("Approved","Rejected","Closed") for r in rows)
 by_type={}
 for r in rows:
  x=by_type.setdefault(r.entity_type,{"entity_type":r.entity_type,"total":0,"completed":0})
  x["total"]+=1; x["completed"]+=r.status in ("Approved","Rejected","Closed")
 for x in by_type.values(): x["completion_rate"]=round(x["completed"]/x["total"],4) if x["total"] else 0
 return {"total":total,"completed":completed,"active":total-completed,"completion_rate":round(completed/total,4) if total else 0,"by_entity_type":sorted(by_type.values(),key=lambda x:x["entity_type"])}
