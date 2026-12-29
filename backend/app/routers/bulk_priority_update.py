from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record, Activity

router = APIRouter(prefix="/api/records", tags=["records"])
ALLOWED_PRIORITIES = {"Low", "Normal", "High", "Critical"}

class BulkPriorityUpdate(BaseModel):
    record_ids: list[int] = Field(min_length=1, max_length=100)
    priority: str
    actor: str = Field(default="Demo Operator", min_length=1, max_length=120)

@router.patch("/bulk-priority")
def bulk_priority(payload: BulkPriorityUpdate, db: Session = Depends(get_db)):
    if payload.priority not in ALLOWED_PRIORITIES:
        raise HTTPException(400, "priority must be Low, Normal, High, or Critical")
    if len(set(payload.record_ids)) != len(payload.record_ids):
        raise HTTPException(400, "Duplicate record IDs are not allowed")
    rows = [db.get(Record, rid) for rid in payload.record_ids]
    if any(row is None for row in rows):
        raise HTTPException(404, "One or more records were not found")
    if any(row.archived for row in rows):
        raise HTTPException(409, "Archived records cannot be changed")
    for row in rows:
        previous = row.priority
        row.priority = payload.priority
        row.version += 1
        db.add(Activity(record_id=row.id, actor=payload.actor.strip(), action="priority_changed",
                        details=f"Priority changed from {previous} to {payload.priority}"))
    db.commit()
    return {"updated": len(rows), "priority": payload.priority}
