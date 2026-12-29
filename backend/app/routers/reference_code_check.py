from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record

router = APIRouter(prefix="/api/records", tags=["records"])

@router.get("/reference-code/check")
def check_reference_code(code: str = Query(min_length=2, max_length=40),
                         exclude_record_id: int | None = Query(default=None, ge=1),
                         db: Session = Depends(get_db)):
    normalized = code.strip().upper()
    if len(normalized) < 2:
        raise HTTPException(400, "Reference code must contain at least 2 characters")
    stmt = select(Record).where(Record.code == normalized)
    if exclude_record_id is not None:
        stmt = stmt.where(Record.id != exclude_record_id)
    match = db.scalar(stmt)
    return {"code": normalized, "available": match is None,
            "existing_record_id": match.id if match else None}
