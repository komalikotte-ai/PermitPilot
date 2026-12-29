from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Directory"])
@router.get("/api/directory/owners")
def owners(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False)).all(); data={}
 for r in rows:
  x=data.setdefault(r.owner,{"owner":r.owner,"records":0,"active":0,"entity_types":set()}); x["records"]+=1; x["active"]+=r.status not in ("Approved","Rejected","Closed"); x["entity_types"].add(r.entity_type)
 return [{"owner":x["owner"],"records":x["records"],"active":x["active"],"entity_types":sorted(x["entity_types"])} for x in sorted(data.values(),key=lambda x:x["owner"].lower())]
