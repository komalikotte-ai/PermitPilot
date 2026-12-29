from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record, Activity

router = APIRouter(prefix="/api/records", tags=["records"])

class BulkCategoryUpdate(BaseModel):
    record_ids: list[int] = Field(min_length=1, max_length=100)
    category: str = Field(min_length=2, max_length=80)
    actor: str = Field(default="Demo Operator", min_length=1, max_length=120)

    @field_validator("category")
    @classmethod
    def clean_category(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Category cannot be blank")
        return value

@router.patch("/bulk-category")
def bulk_category(payload: BulkCategoryUpdate, db: Session = Depends(get_db)):
    if len(set(payload.record_ids)) != len(payload.record_ids):
        raise HTTPException(400, "Duplicate record IDs are not allowed")
    rows = [db.get(Record, rid) for rid in payload.record_ids]
    if any(row is None for row in rows):
        raise HTTPException(404, "One or more records were not found")
    if any(row.archived for row in rows):
        raise HTTPException(409, "Archived records cannot be changed")
    for row in rows:
        old = row.category
        row.category = payload.category
        row.version += 1
        db.add(Activity(record_id=row.id, actor=payload.actor.strip(), action="category_changed",
                        details=f"Category changed from {old} to {payload.category}"))
    db.commit()
    return {"updated": len(rows), "category": payload.category}
