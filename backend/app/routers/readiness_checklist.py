from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Readiness"])
@router.get("/api/records/{record_id}/readiness")
def readiness(record_id:int,db:Session=Depends(get_db)):
 r=db.get(Record,record_id)
 if not r: raise HTTPException(404,"Record not found")
 checks=[("name",bool(r.name.strip())),("reference_code",bool(r.code.strip())),("owner_assigned",bool(r.owner and r.owner!="Unassigned")),("description",bool(r.description.strip())),("due_date",bool(r.due_date))]
 return {"record_id":r.id,"ready":all(ok for _,ok in checks),"completed":sum(ok for _,ok in checks),"total":len(checks),"checks":[{"item":name,"complete":ok} for name,ok in checks]}
