from fastapi import APIRouter,Depends,Query
from sqlalchemy import select,or_
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Search"])
@router.get("/api/search/records")
def search(q:str=Query(min_length=1,max_length=120),entity_type:str|None=None,owner:str|None=None,priority:str|None=None,db:Session=Depends(get_db)):
 stmt=select(Record).where(Record.archived==False); term=f"%{q.strip()}%"; stmt=stmt.where(or_(Record.name.ilike(term),Record.code.ilike(term),Record.description.ilike(term)))
 if entity_type: stmt=stmt.where(Record.entity_type==entity_type)
 if owner: stmt=stmt.where(Record.owner.ilike(owner.strip()))
 if priority: stmt=stmt.where(Record.priority==priority)
 return [{"id":r.id,"code":r.code,"name":r.name,"entity_type":r.entity_type,"owner":r.owner,"priority":r.priority,"status":r.status} for r in db.scalars(stmt.order_by(Record.updated_at.desc()).limit(100)).all()]
