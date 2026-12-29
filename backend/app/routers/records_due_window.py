from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record

router = APIRouter(prefix="/api/records", tags=["records"])

@router.get("/due-window")
def due_window(start: str = Query(min_length=10, max_length=10),
               end: str = Query(min_length=10, max_length=10),
               entity_type: str | None = None, limit: int = Query(100, ge=1, le=500),
               offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    try:
        start_date, end_date = date.fromisoformat(start), date.fromisoformat(end)
    except ValueError:
        raise HTTPException(400, "Dates must use YYYY-MM-DD format")
    if start_date > end_date:
        raise HTTPException(400, "start must not be after end")
    stmt = select(Record).where(Record.archived == False, Record.due_date >= start,
                                Record.due_date <= end)
    if entity_type:
        stmt = stmt.where(Record.entity_type == entity_type)
    rows = db.scalars(stmt.order_by(Record.due_date, Record.id).limit(limit).offset(offset)).all()
    return [{"id": r.id, "code": r.code, "name": r.name, "entity_type": r.entity_type,
             "owner": r.owner, "status": r.status, "priority": r.priority, "due_date": r.due_date}
            for r in rows]
