from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Analytics"])
@router.get("/api/analytics/priority-by-status")
def priority_by_status(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False)).all(); matrix={}
 for r in rows:
  matrix.setdefault(r.status,{})[r.priority]=matrix.setdefault(r.status,{}).get(r.priority,0)+1
 return {"statuses":[{"status":status,"priorities":counts,"total":sum(counts.values())} for status,counts in sorted(matrix.items())]}
