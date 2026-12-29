from datetime import date
from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Compliance"])
@router.get("/api/reports/due-date-compliance")
def due_date_compliance(db:Session=Depends(get_db)):
 today=date.today().isoformat(); rows=db.scalars(select(Record).where(Record.archived==False,Record.due_date.is_not(None))).all()
 completed=[r for r in rows if r.status in ("Approved","Rejected","Closed")]; open_rows=[r for r in rows if r not in completed]
 overdue_open=[r for r in open_rows if r.due_date<today]; on_time_open=[r for r in open_rows if r.due_date>=today]
 return {"with_due_date":len(rows),"completed":len(completed),"open":len(open_rows),"overdue_open":len(overdue_open),"on_time_open":len(on_time_open),"overdue_rate":round(len(overdue_open)/len(open_rows),4) if open_rows else 0}
