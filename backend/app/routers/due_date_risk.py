from datetime import date,timedelta
from fastapi import APIRouter,Depends,Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Risk reports"])
@router.get("/api/reports/due-date-risk")
def due_date_risk(window_days:int=Query(14,ge=1,le=90),db:Session=Depends(get_db)):
 today=date.today(); end=today+timedelta(days=window_days); rows=db.scalars(select(Record).where(Record.archived==False,Record.due_date.is_not(None))).all(); result=[]
 for r in rows:
  try: due=date.fromisoformat(r.due_date)
  except (TypeError,ValueError): continue
  if due<=end and r.status not in ("Approved","Rejected","Closed"):
   result.append({"id":r.id,"code":r.code,"name":r.name,"owner":r.owner,"due_date":r.due_date,"days_remaining":(due-today).days,"status":r.status,"priority":r.priority})
 result.sort(key=lambda x:(x["days_remaining"],x["due_date"]))
 return {"window_days":window_days,"count":len(result),"records":result}
