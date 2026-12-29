from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import date
from .models import Record, Activity
from .domain import validate_entity, validate_transition

def audit(db: Session, action: str, details: str, record_id=None, actor="Demo Operator"):
    db.add(Activity(record_id=record_id, action=action, details=details, actor=actor))

def create_record(db: Session, payload):
    validate_entity(payload.entity_type)
    if db.scalar(select(Record).where(Record.code == payload.code)):
        raise ValueError("Reference code already exists")
    row = Record(**payload.model_dump())
    db.add(row)
    db.flush()
    audit(db, "created", f"Created {row.code}: {row.name}", row.id)
    db.commit()
    db.refresh(row)
    return row

def update_record(db: Session, row, payload):
    changes = payload.model_dump(exclude_unset=True)
    if changes.get("status") is not None:
        validate_transition(row.status, changes["status"])
    for key, value in changes.items():
        if value is not None:
            setattr(row, key, value)
    row.version += 1
    audit(db, "updated", f"Updated {row.code}: {', '.join(changes)}", row.id)
    db.commit()
    db.refresh(row)
    return row

def transition(db: Session, row, target, actor, note):
    validate_transition(row.status, target)
    before = row.status
    row.status = target
    row.version += 1
    audit(db, "status_changed", f"{before} -> {target}. {note}".strip(), row.id, actor)
    db.commit()
    db.refresh(row)
    return row

def overdue(row):
    if not row.due_date or row.status in ("Approved","Completed","Rejected"):
        return False
    try:
        return date.fromisoformat(row.due_date) < date.today()
    except ValueError:
        return False
