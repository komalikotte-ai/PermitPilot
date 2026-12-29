from datetime import datetime,timedelta
from fastapi import APIRouter,Depends,Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Monitoring"])
@router.get("/api/reports/stale-records")
def stale(days:int=Query(14,ge=1,le=365),db:Session=Depends(get_db)):
 cutoff=datetime.utcnow()-timedelta(days=days); rows=db.scalars(select(Record).where(Record.archived==False,Record.updated_at<cutoff).order_by(Record.updated_at)).all()
 return {"threshold_days":days,"count":len(rows),"records":[{"id":r.id,"code":r.code,"name":r.name,"status":r.status,"updated_at":r.updated_at.isoformat()} for r in rows]}
