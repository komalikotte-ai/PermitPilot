from sqlalchemy import select
from .database import SessionLocal
from .models import Record, Activity

SEED = [["applications", "PER-001", "Riverside Apartments", "Construction", "Asha Rao", "In Review", "2026-12-30"], ["applications", "PER-002", "Community Food Festival", "Event", "City Events", "Submitted", "2026-12-31"], ["applications", "PER-003", "Northside Renovation", "Renovation", "Rahul Mehta", "Approved", "2026-12-20"], ["documents", "DOC-001", "Site plan and drawings", "Plans", "Asha Rao", "Verified", "2026-12-28"], ["documents", "DOC-002", "Fire safety certificate", "Safety", "City Events", "Open", "2026-12-31"], ["inspections", "INSP-001", "Structural inspection", "Structural", "Inspector 01", "Scheduled", "2027-01-03"], ["reviews", "REV-001", "Zoning review", "Zoning", "Reviewer 01", "In Progress", "2026-12-29"], ["tasks", "TSK-001", "Verify submitted drawings", "Review", "Reviewer 01", "Open", "2026-12-29"]]
def seed():
    db = SessionLocal()
    try:
        if db.scalar(select(Record.id).limit(1)):
            return
        for entity, code, name, category, owner, status, due in SEED:
            row = Record(entity_type=entity, code=code, name=name, category=category, owner=owner, status=status, due_date=due, description=f"Demo record for {name}")
            db.add(row)
            db.flush()
            db.add(Activity(record_id=row.id, action="seeded", details=f"Created sample {code}", actor="System"))
        db.commit()
    finally:
        db.close()
