from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record, Activity

router = APIRouter(prefix="/api/records", tags=["records"])

class BulkDescriptionUpdate(BaseModel):
    record_ids: list[int] = Field(min_length=1, max_length=100)
    description: str = Field(max_length=10000)
    actor: str = Field(default="Demo Operator", min_length=1, max_length=120)

@router.patch("/bulk-description")
def bulk_description(payload: BulkDescriptionUpdate, db: Session = Depends(get_db)):
    if len(set(payload.record_ids)) != len(payload.record_ids):
        raise HTTPException(400, "Duplicate record IDs are not allowed")
    rows = [db.get(Record, rid) for rid in payload.record_ids]
    if any(row is None for row in rows):
        raise HTTPException(404, "One or more records were not found")
    if any(row.archived for row in rows):
        raise HTTPException(409, "Archived records cannot be changed")
    for row in rows:
        row.description = payload.description
        row.version += 1
        db.add(Activity(record_id=row.id, actor=payload.actor.strip(), action="description_changed",
                        details=f"Updated description for {row.code}"))
    db.commit()
    return {"updated": len(rows)}
