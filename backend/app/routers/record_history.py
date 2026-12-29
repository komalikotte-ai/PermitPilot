from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import select,desc
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record,Activity
router=APIRouter(tags=["History"])
@router.get("/api/records/{record_id}/history")
def history(record_id:int,db:Session=Depends(get_db)):
 if not db.get(Record,record_id): raise HTTPException(404,"Record not found")
 rows=db.scalars(select(Activity).where(Activity.record_id==record_id).order_by(desc(Activity.created_at))).all()
 return [{"id":x.id,"actor":x.actor,"action":x.action,"details":x.details,"created_at":x.created_at.isoformat()} for x in rows]
