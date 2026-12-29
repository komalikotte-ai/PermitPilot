from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record, Activity

router = APIRouter(prefix="/api/records", tags=["records"])

class BulkDueDateUpdate(BaseModel):
    record_ids: list[int] = Field(min_length=1, max_length=100)
    due_date: str | None
    actor: str = Field(default="Demo Operator", min_length=1, max_length=120)

@router.patch("/bulk-due-date")
def bulk_due_date(payload: BulkDueDateUpdate, db: Session = Depends(get_db)):
    if len(set(payload.record_ids)) != len(payload.record_ids):
        raise HTTPException(400, "Duplicate record IDs are not allowed")
    if payload.due_date is not None:
        try:
            date.fromisoformat(payload.due_date)
        except ValueError:
            raise HTTPException(400, "due_date must use YYYY-MM-DD format")
    rows = [db.get(Record, rid) for rid in payload.record_ids]
    if any(row is None for row in rows):
        raise HTTPException(404, "One or more records were not found")
    if any(row.archived for row in rows):
        raise HTTPException(409, "Archived records cannot be changed")
    for row in rows:
        previous = row.due_date
        row.due_date = payload.due_date
        row.version += 1
        db.add(Activity(record_id=row.id, actor=payload.actor.strip(), action="due_date_changed",
                        details=f"Due date changed from {previous or 'none'} to {payload.due_date or 'none'}"))
    db.commit()
    return {"updated": len(rows), "due_date": payload.due_date}
