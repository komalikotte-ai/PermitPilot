from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, or_, desc
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record, SavedFilter

router = APIRouter(tags=["Saved Filters"])

@router.get("/api/saved-filters/{filter_id}/results")
def execute_saved_filter(filter_id: int, limit: int = Query(100, ge=1, le=500),
                         offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    saved = db.get(SavedFilter, filter_id)
    if saved is None:
        raise HTTPException(404, "Saved filter not found")
    query = select(Record).where(Record.archived.is_(False))
    if saved.entity_type:
        query = query.where(Record.entity_type == saved.entity_type)
    if saved.status:
        query = query.where(Record.status == saved.status)
    if saved.query and saved.query.strip():
        term = f"%{saved.query.strip()}%"
        query = query.where(or_(Record.name.ilike(term), Record.code.ilike(term),
                                Record.owner.ilike(term), Record.description.ilike(term)))
    records = db.scalars(query.order_by(desc(Record.updated_at), desc(Record.id))
                         .limit(limit).offset(offset)).all()
    return [{"id": row.id, "entity_type": row.entity_type, "code": row.code,
             "name": row.name, "category": row.category, "owner": row.owner,
             "status": row.status, "priority": row.priority, "due_date": row.due_date,
             "version": row.version} for row in records]
