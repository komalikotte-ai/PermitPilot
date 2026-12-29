from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
from ..domain import TRANSITIONS

router = APIRouter(prefix="/api/records", tags=["workflow"])

@router.get("/{record_id}/transition-options")
def transition_options(record_id: int, db: Session = Depends(get_db)):
    row = db.get(Record, record_id)
    if row is None:
        raise HTTPException(404, "Record not found")
    if row.archived:
        return {"record_id": row.id, "current_status": row.status, "allowed_transitions": [],
                "reason": "Archived records cannot change workflow status"}
    return {"record_id": row.id, "current_status": row.status,
            "allowed_transitions": TRANSITIONS.get(row.status, [])}
