from collections import Counter
from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Analytics"])
@router.get("/api/analytics/monthly-created")
def monthly_created(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).order_by(Record.created_at)).all(); counts=Counter(r.created_at.strftime("%Y-%m") for r in rows)
 return {"months":[{"month":m,"created":counts[m]} for m in sorted(counts)]}
