from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Data quality"])
@router.get("/api/reports/data-quality")
def quality(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False)).all(); issues=[]
 for r in rows:
  for field,missing in [("owner",not r.owner or r.owner=="Unassigned"),("description",not r.description.strip()),("due_date",not r.due_date)]:
   if missing: issues.append({"record_id":r.id,"code":r.code,"field":field})
 return {"records_checked":len(rows),"issue_count":len(issues),"issues":issues}
