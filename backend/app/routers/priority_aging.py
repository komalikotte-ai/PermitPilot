from datetime import datetime
from fastapi import APIRouter,Depends,Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Risk reports"])
@router.get("/api/reports/priority-aging")
def priority_aging(min_age_days:int=Query(7,ge=1,le=365),db:Session=Depends(get_db)):
 now=datetime.utcnow(); rows=db.scalars(select(Record).where(Record.archived==False,Record.priority.in_(["High","Critical"]))).all(); result=[]
 for r in rows:
  age=max(0,(now-r.created_at.replace(tzinfo=None)).days)
  if age>=min_age_days and r.status not in ("Approved","Rejected","Closed"):
   result.append({"id":r.id,"code":r.code,"name":r.name,"priority":r.priority,"status":r.status,"owner":r.owner,"age_days":age})
 return {"minimum_age_days":min_age_days,"count":len(result),"records":sorted(result,key=lambda x:(-x["age_days"],x["priority"]))}
