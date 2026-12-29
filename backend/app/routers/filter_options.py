from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
from ..domain import ENTITY_TYPES
router=APIRouter(tags=["Filters"])
@router.get("/api/records/filter-options")
def filter_options(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False)).all()
 return {"entity_types":sorted(set(ENTITY_TYPES)),"statuses":sorted({r.status for r in rows}),"priorities":sorted({r.priority for r in rows}),"owners":sorted({r.owner for r in rows if r.owner}),"categories":sorted({r.category for r in rows if r.category})}
