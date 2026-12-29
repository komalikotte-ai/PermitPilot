import csv
import io
from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
from ..domain import ENTITY_TYPES, STATUSES
from ..csv_safety import spreadsheet_safe

router = APIRouter(prefix="/api/records", tags=["records"])

@router.get("/export.csv")
def export_records(entity_type: str | None = None, status: str | None = None,
                   owner: str | None = None, include_archived: bool = False,
                   db: Session = Depends(get_db)):
    if entity_type and entity_type not in ENTITY_TYPES:
        raise HTTPException(400, f"Unsupported entity type: {entity_type}")
    if status and status not in STATUSES:
        raise HTTPException(400, f"Unknown status: {status}")
    stmt = select(Record)
    if not include_archived:
        stmt = stmt.where(Record.archived == False)
    if entity_type:
        stmt = stmt.where(Record.entity_type == entity_type)
    if status:
        stmt = stmt.where(Record.status == status)
    if owner:
        stmt = stmt.where(Record.owner.ilike(f"%{owner.strip()}%"))
    rows = db.scalars(stmt.order_by(Record.id)).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "entity_type", "code", "name", "category", "owner", "status",
                     "priority", "due_date", "description", "archived", "version"])
    for row in rows:
        values = [row.id, row.entity_type, row.code, row.name, row.category, row.owner,
                  row.status, row.priority, row.due_date, row.description, row.archived, row.version]
        writer.writerow([values[0], *(spreadsheet_safe(v) for v in values[1:])])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=permitpilot-filtered-records.csv"})
