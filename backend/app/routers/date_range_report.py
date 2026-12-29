from datetime import date
from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Reports"])
@router.get("/api/reports/records-by-date")
def records_by_date(start_date:str=Query(...),end_date:str=Query(...),db:Session=Depends(get_db)):
 try: start=date.fromisoformat(start_date); end=date.fromisoformat(end_date)
 except ValueError: raise HTTPException(400,"Dates must use YYYY-MM-DD format")
 if start>end: raise HTTPException(400,"start_date must not be after end_date")
 rows=db.scalars(select(Record).where(Record.archived==False,Record.due_date>=start.isoformat(),Record.due_date<=end.isoformat()).order_by(Record.due_date)).all()
 return {"start_date":start.isoformat(),"end_date":end.isoformat(),"count":len(rows),"records":[{"id":r.id,"code":r.code,"name":r.name,"due_date":r.due_date,"owner":r.owner,"status":r.status} for r in rows]}
