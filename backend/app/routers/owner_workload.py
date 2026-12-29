from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Workload"])
@router.get("/api/analytics/owner-workload")
def owner_workload(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False)).all(); result={}
 for r in rows:
  item=result.setdefault(r.owner,{"owner":r.owner,"total":0,"open":0,"overdue":0,"high_priority":0})
  item["total"]+=1; item["open"]+=r.status not in ("Approved","Rejected","Closed"); item["high_priority"]+=r.priority in ("High","Critical")
  item["overdue"]+=bool(r.due_date and r.due_date < __import__("datetime").date.today().isoformat() and r.status not in ("Approved","Rejected","Closed"))
 return sorted(result.values(),key=lambda x:(-x["overdue"],-x["total"],x["owner"].lower()))
