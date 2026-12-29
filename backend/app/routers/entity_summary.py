from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Analytics"])
@router.get("/api/analytics/entity-types")
def entity_summary(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False)).all(); groups={}
 for r in rows:
  x=groups.setdefault(r.entity_type,{"entity_type":r.entity_type,"total":0,"statuses":{}}); x["total"]+=1; x["statuses"][r.status]=x["statuses"].get(r.status,0)+1
 return sorted(groups.values(),key=lambda x:x["entity_type"])
