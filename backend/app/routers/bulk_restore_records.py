from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record, Activity

router = APIRouter(prefix="/api/records", tags=["records"])

class BulkRestore(BaseModel):
    record_ids: list[int] = Field(min_length=1, max_length=100)
    actor: str = Field(default="Demo Operator", min_length=1, max_length=120)

@router.post("/restore-selected")
def restore_selected(payload: BulkRestore, db: Session = Depends(get_db)):
    if len(set(payload.record_ids)) != len(payload.record_ids):
        raise HTTPException(400, "Duplicate record IDs are not allowed")
    rows = [db.get(Record, rid) for rid in payload.record_ids]
    if any(row is None for row in rows):
        raise HTTPException(404, "One or more records were not found")
    restored = 0
    for row in rows:
        if row.archived:
            row.archived = False
            row.version += 1
            restored += 1
            db.add(Activity(record_id=row.id, actor=payload.actor.strip(), action="restored",
                            details=f"Restored {row.code} in bulk"))
    db.commit()
    return {"restored": restored, "unchanged": len(rows) - restored}
