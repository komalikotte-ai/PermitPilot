from datetime import datetime,timezone
from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Analytics"])
@router.get("/api/reports/record-age")
def record_age(db:Session=Depends(get_db)):
 now=datetime.utcnow(); rows=db.scalars(select(Record).where(Record.archived==False)).all(); buckets={"0-7 days":0,"8-30 days":0,"31-90 days":0,"over 90 days":0}
 items=[]
 for r in rows:
  age=max(0,(now-r.created_at.replace(tzinfo=None)).days)
  key="0-7 days" if age<=7 else "8-30 days" if age<=30 else "31-90 days" if age<=90 else "over 90 days"; buckets[key]+=1
  items.append({"id":r.id,"code":r.code,"name":r.name,"age_days":age,"bucket":key})
 return {"total":len(items),"buckets":buckets,"records":sorted(items,key=lambda x:-x["age_days"])}
