from fastapi import APIRouter,Depends
from sqlalchemy import select,func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Analytics"])
@router.get("/api/analytics/record-counts")
def counts(db:Session=Depends(get_db)):
 active=db.scalar(select(func.count()).select_from(Record).where(Record.archived==False)) or 0; archived=db.scalar(select(func.count()).select_from(Record).where(Record.archived==True)) or 0
 return {"active":active,"archived":archived,"total":active+archived}
