from datetime import date,timedelta
from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Scheduling"])
@router.get("/api/analytics/deadline-buckets")
def deadline_buckets(db:Session=Depends(get_db)):
 today=date.today(); buckets={"overdue":0,"due_today":0,"next_7_days":0,"next_30_days":0,"later":0,"undated":0}; rows=db.scalars(select(Record).where(Record.archived==False)).all()
 for r in rows:
  if not r.due_date: buckets["undated"]+=1; continue
  try: due=date.fromisoformat(r.due_date)
  except ValueError: buckets["undated"]+=1; continue
  if due<today: buckets["overdue"]+=1
  elif due==today: buckets["due_today"]+=1
  elif due<=today+timedelta(days=7): buckets["next_7_days"]+=1
  elif due<=today+timedelta(days=30): buckets["next_30_days"]+=1
  else: buckets["later"]+=1
 return {"as_of":today.isoformat(),"buckets":buckets,"total":sum(buckets.values())}
