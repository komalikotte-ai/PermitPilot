from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Workflow board"])
@router.get("/api/boards/status")
def board(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False).order_by(Record.updated_at.desc())).all(); groups={}
 for r in rows: groups.setdefault(r.status,[]).append({"id":r.id,"code":r.code,"name":r.name,"owner":r.owner,"priority":r.priority,"due_date":r.due_date})
 return {"columns":[{"status":k,"count":len(v),"records":v} for k,v in sorted(groups.items())]}
