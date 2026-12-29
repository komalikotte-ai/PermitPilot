import csv
import io
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select, desc
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Notification
from ..csv_safety import spreadsheet_safe

router = APIRouter(prefix="/api/notifications", tags=["notifications"])

@router.get("/export.csv")
def export_notifications(unread_only: bool = False, limit: int = Query(5000, ge=1, le=10000),
                         db: Session = Depends(get_db)):
    stmt = select(Notification)
    if unread_only:
        stmt = stmt.where(Notification.read == False)
    rows = db.scalars(stmt.order_by(desc(Notification.created_at), desc(Notification.id)).limit(limit)).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "title", "message", "read", "created_at"])
    for row in rows:
        writer.writerow([row.id, *(spreadsheet_safe(v) for v in
                        [row.title, row.message, row.read, row.created_at.isoformat()])])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=permitpilot-notifications.csv"})
