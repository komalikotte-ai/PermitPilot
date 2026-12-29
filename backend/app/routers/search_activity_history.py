from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Activity

router = APIRouter(tags=["Activity"])

@router.get("/api/activity/history")
def activity_history(actor: str | None = None, action: str | None = None,
                     record_id: int | None = Query(default=None, ge=1),
                     since: str | None = None, until: str | None = None,
                     limit: int = Query(50, ge=1, le=200),
                     offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    try:
        start = datetime.fromisoformat(since) if since else None
        end = datetime.fromisoformat(until) if until else None
    except ValueError as exc:
        raise HTTPException(400, "Date filters must be valid ISO-8601 datetimes") from exc
    if start and end and start > end:
        raise HTTPException(400, "since must not be later than until")
    stmt = select(Activity)
    if actor and actor.strip():
        stmt = stmt.where(Activity.actor.ilike(f"%{actor.strip()}%"))
    if action and action.strip():
        stmt = stmt.where(Activity.action == action.strip())
    if record_id is not None:
        stmt = stmt.where(Activity.record_id == record_id)
    if start:
        stmt = stmt.where(Activity.created_at >= start)
    if end:
        stmt = stmt.where(Activity.created_at <= end)
    rows = db.scalars(stmt.order_by(desc(Activity.created_at), desc(Activity.id))
                      .limit(limit).offset(offset)).all()
    return [{"id": row.id, "record_id": row.record_id, "actor": row.actor,
             "action": row.action, "details": row.details,
             "created_at": row.created_at.isoformat()} for row in rows]
