import csv
import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record, Comment
from ..csv_safety import spreadsheet_safe

router = APIRouter(prefix="/api/records", tags=["comments"])

@router.get("/{record_id}/comments/export.csv")
def export_comments(record_id: int, db: Session = Depends(get_db)):
    if db.get(Record, record_id) is None:
        raise HTTPException(404, "Record not found")
    rows = db.scalars(select(Comment).where(Comment.record_id == record_id)
                      .order_by(Comment.created_at, Comment.id)).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "record_id", "author", "body", "created_at"])
    for row in rows:
        writer.writerow([row.id, row.record_id, *(spreadsheet_safe(v) for v in
                        [row.author, row.body, row.created_at.isoformat()])])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": f"attachment; filename=record-{record_id}-comments.csv"})
