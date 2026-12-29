from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record, Activity

router = APIRouter(tags=["Records"])

class ArchiveSelection(BaseModel):
    record_ids: list[int] = Field(min_length=1, max_length=100)
    actor: str = Field(default="Demo Operator", min_length=1, max_length=120)

@router.post("/api/records/archive-selected")
def archive_selected(payload: ArchiveSelection, db: Session = Depends(get_db)):
    if len(set(payload.record_ids)) != len(payload.record_ids):
        raise HTTPException(400, "Duplicate record IDs are not allowed")
    records = [db.get(Record, rid) for rid in payload.record_ids]
    if any(record is None for record in records):
        raise HTTPException(404, "One or more records were not found")
    changed = [record for record in records if not record.archived]
    for record in changed:
        record.archived = True
        record.version += 1
        db.add(Activity(record_id=record.id, actor=payload.actor.strip(), action="archived",
                        details=f"Archived {record.code} through bulk selection"))
    db.commit()
    return {"requested": len(records), "archived": len(changed),
            "already_archived": len(records) - len(changed)}
