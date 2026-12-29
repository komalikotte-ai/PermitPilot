from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record, Activity

router = APIRouter(tags=["Records"])

@router.post("/api/records/{record_id}/restore")
def restore_record(record_id: int, actor: str = Query("Demo Operator", min_length=1, max_length=120), db: Session = Depends(get_db)):
    row = db.get(Record, record_id)
    if row is None:
        raise HTTPException(404, "Record not found")
    if not row.archived:
        return {"success": True, "id": record_id, "already_active": True}
    row.archived = False
    row.version += 1
    db.add(Activity(record_id=row.id, actor=actor.strip(), action="restored", details=f"Restored {row.code} from archive"))
    db.commit()
    return {"success": True, "id": record_id, "version": row.version}
