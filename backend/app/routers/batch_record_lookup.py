from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record

router = APIRouter(prefix="/api/records", tags=["records"])

class BatchCodeLookup(BaseModel):
    codes: list[str] = Field(min_length=1, max_length=100)
    include_archived: bool = False

@router.post("/lookup-by-code")
def lookup_by_code(payload: BatchCodeLookup, db: Session = Depends(get_db)):
    normalized = [code.strip().upper() for code in payload.codes]
    if any(len(code) < 2 or len(code) > 40 for code in normalized):
        raise HTTPException(400, "Each reference code must contain 2 to 40 characters")
    if len(set(normalized)) != len(normalized):
        raise HTTPException(400, "Duplicate reference codes are not allowed")
    stmt = select(Record).where(Record.code.in_(normalized))
    if not payload.include_archived:
        stmt = stmt.where(Record.archived == False)
    rows = db.scalars(stmt).all()
    by_code = {row.code: row for row in rows}
    found = [{"id": by_code[c].id, "code": c, "name": by_code[c].name,
              "entity_type": by_code[c].entity_type, "status": by_code[c].status}
             for c in normalized if c in by_code]
    return {"found": found, "missing_codes": [c for c in normalized if c not in by_code]}
