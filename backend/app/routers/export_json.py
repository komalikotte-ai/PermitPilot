from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Exports"])
@router.get("/api/reports/export.json")
def export_json(include_archived:bool=False,db:Session=Depends(get_db)):
 stmt=select(Record)
 if not include_archived: stmt=stmt.where(Record.archived==False)
 rows=db.scalars(stmt.order_by(Record.id)).all()
 return {"count":len(rows),"records":[{"id":r.id,"entity_type":r.entity_type,"code":r.code,"name":r.name,"category":r.category,"owner":r.owner,"status":r.status,"priority":r.priority,"description":r.description,"due_date":r.due_date,"archived":r.archived,"version":r.version} for r in rows]}
