from fastapi import APIRouter,Depends
from sqlalchemy import select,func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Data quality"])
@router.get("/api/reports/duplicate-names")
def duplicate_names(db:Session=Depends(get_db)):
 rows=db.execute(select(func.lower(func.trim(Record.name)),func.count(Record.id)).where(Record.archived==False).group_by(func.lower(func.trim(Record.name))).having(func.count(Record.id)>1)).all(); groups=[]
 for normalized,count in rows:
  matches=db.scalars(select(Record).where(Record.archived==False,func.lower(func.trim(Record.name))==normalized).order_by(Record.id)).all()
  groups.append({"normalized_name":normalized,"count":count,"records":[{"id":r.id,"code":r.code,"name":r.name,"entity_type":r.entity_type} for r in matches]})
 return {"duplicate_groups":groups,"count":len(groups)}
