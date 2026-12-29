import csv
import io
from datetime import datetime
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select, desc
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Activity
from ..csv_safety import spreadsheet_safe

router = APIRouter(prefix="/api/activity", tags=["activity"])

@router.get("/export.csv")
def export_activity(actor: str | None = None, action: str | None = None,
                    record_id: int | None = None, limit: int = Query(5000, ge=1, le=10000),
                    db: Session = Depends(get_db)):
    stmt = select(Activity)
    if actor:
        stmt = stmt.where(Activity.actor.ilike(f"%{actor.strip()}%"))
    if action:
        stmt = stmt.where(Activity.action == action.strip())
    if record_id is not None:
        stmt = stmt.where(Activity.record_id == record_id)
    rows = db.scalars(stmt.order_by(desc(Activity.created_at), desc(Activity.id)).limit(limit)).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "record_id", "actor", "action", "details", "created_at"])
    for row in rows:
        writer.writerow([row.id, row.record_id, *(spreadsheet_safe(v) for v in
                        [row.actor, row.action, row.details, row.created_at.isoformat()])])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=permitpilot-activity.csv"})
