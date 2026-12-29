from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record

router = APIRouter(prefix="/api/owners", tags=["owners"])

@router.get("")
def owner_directory(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Record.owner, func.count(Record.id))
        .where(Record.archived == False)
        .group_by(Record.owner)
        .order_by(func.lower(Record.owner))
    ).all()
    return [{"owner": owner, "active_record_count": count} for owner, count in rows]
