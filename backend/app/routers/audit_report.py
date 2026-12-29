from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, desc
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Activity
router=APIRouter(tags=["Audit reports"])
@router.get("/api/audit/report")
def audit_report(limit:int=Query(100,ge=1,le=500),db:Session=Depends(get_db)):
 rows=db.scalars(select(Activity).order_by(desc(Activity.created_at)).limit(limit)).all()
 counts={}
 for row in rows: counts[row.action]=counts.get(row.action,0)+1
 return {"total_events":len(rows),"by_action":counts,"events":[{"id":x.id,"record_id":x.record_id,"actor":x.actor,"action":x.action,"details":x.details,"created_at":x.created_at.isoformat()} for x in rows]}
