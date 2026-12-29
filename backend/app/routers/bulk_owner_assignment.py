from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record,Activity
router=APIRouter(tags=["Bulk operations"])
class OwnerAssignment(BaseModel):
 record_ids:list[int]=Field(min_length=1,max_length=100)
 owner:str=Field(min_length=2,max_length=120)
 actor:str="Demo Operator"
@router.post("/api/records/bulk-owner")
def bulk_owner(payload:OwnerAssignment,db:Session=Depends(get_db)):
 if len(set(payload.record_ids))!=len(payload.record_ids): raise HTTPException(400,"Duplicate record IDs are not allowed")
 rows=[db.get(Record,rid) for rid in payload.record_ids]
 if any(r is None for r in rows): raise HTTPException(404,"One or more records were not found")
 for r in rows:
  previous=r.owner; r.owner=payload.owner.strip(); r.version+=1
  db.add(Activity(record_id=r.id,actor=payload.actor,action="owner_assigned",details=f"Owner changed from {previous} to {r.owner}"))
 db.commit()
 return {"updated":len(rows),"owner":payload.owner.strip()}
