from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Data quality"])
@router.get("/api/reports/unassigned-records")
def unassigned_records(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False,Record.owner=="Unassigned").order_by(Record.updated_at.desc())).all()
 return {"count":len(rows),"records":[{"id":r.id,"code":r.code,"name":r.name,"entity_type":r.entity_type,"status":r.status,"priority":r.priority} for r in rows]}
