from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..domain import ENTITY_TYPES, STATUSES
from ..models import SavedFilter

router = APIRouter(tags=["Saved Filters"])

class SavedFilterUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    entity_type: Optional[str] = None
    status: Optional[str] = None
    query: Optional[str] = Field(default=None, max_length=180)

    @field_validator("entity_type")
    @classmethod
    def valid_entity(cls, value):
        if value is not None and value not in ENTITY_TYPES:
            raise ValueError(f"Unsupported entity type: {value}")
        return value

    @field_validator("status")
    @classmethod
    def valid_status(cls, value):
        if value is not None and value not in STATUSES:
            raise ValueError(f"Unknown status: {value}")
        return value

@router.patch("/api/saved-filters/{filter_id}")
def update_saved_filter(filter_id: int, payload: SavedFilterUpdate, db: Session = Depends(get_db)):
    row = db.get(SavedFilter, filter_id)
    if row is None:
        raise HTTPException(404, "Saved filter not found")
    changes = payload.model_dump(exclude_unset=True)
    if "name" in changes:
        changes["name"] = changes["name"].strip()
        if len(changes["name"]) < 2:
            raise HTTPException(422, "Filter name must contain at least two non-whitespace characters")
        duplicate = db.scalar(select(SavedFilter).where(SavedFilter.name == changes["name"], SavedFilter.id != filter_id))
        if duplicate:
            raise HTTPException(409, "A filter with this name already exists")
    for key, value in changes.items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "name": row.name, "entity_type": row.entity_type, "status": row.status, "query": row.query}
