from datetime import date
from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Queues"])
@router.get("/api/queues/escalations")
def escalations(db:Session=Depends(get_db)):
 today=date.today().isoformat(); rows=db.scalars(select(Record).where(Record.archived==False)).all(); result=[]
 for r in rows:
  reasons=[]
  if r.priority=="Critical": reasons.append("critical_priority")
  if r.due_date and r.due_date<today and r.status not in ("Approved","Rejected","Closed"): reasons.append("past_due")
  if r.status=="Rejected": reasons.append("rejected")
  if reasons: result.append({"id":r.id,"code":r.code,"name":r.name,"owner":r.owner,"status":r.status,"priority":r.priority,"due_date":r.due_date,"reasons":reasons})
 result.sort(key=lambda x:(0 if "past_due" in x["reasons"] else 1,0 if x["priority"]=="Critical" else 1,x["id"]))
 return {"count":len(result),"records":result}
