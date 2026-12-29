from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import select,or_
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Record relationships"])
@router.get("/api/records/{record_id}/related")
def related_records(record_id:int,limit:int=10,db:Session=Depends(get_db)):
 source=db.get(Record,record_id)
 if not source: raise HTTPException(404,"Record not found")
 limit=max(1,min(limit,50)); stmt=select(Record).where(Record.id!=record_id,Record.archived==False,or_(Record.category==source.category,Record.owner==source.owner,Record.entity_type==source.entity_type))
 rows=db.scalars(stmt.order_by(Record.updated_at.desc()).limit(limit)).all()
 return [{"id":r.id,"code":r.code,"name":r.name,"entity_type":r.entity_type,"category":r.category,"owner":r.owner,"status":r.status,"priority":r.priority} for r in rows]
