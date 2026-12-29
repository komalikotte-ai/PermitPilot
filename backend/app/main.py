import csv, io
from fastapi import FastAPI, Depends, HTTPException, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import select, or_, desc
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import Record, Activity, Comment, SavedFilter, Notification
from .schemas import RecordCreate, RecordUpdate, Transition, CommentCreate, SavedFilterCreate, BulkStatus
from .domain import ENTITY_TYPES, RULES
from .services import create_record, update_record, transition, overdue
from .csv_safety import spreadsheet_safe
from .seed import seed

app = FastAPI(title="PermitPilot API", version="1.0.0", description="Permit lifecycle management for construction and public events.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173","http://localhost:5174","http://127.0.0.1:5174"], allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    Base.metadata.create_all(engine)
    seed()

def serial(row):
    return {"id":row.id,"entity_type":row.entity_type,"code":row.code,"name":row.name,"category":row.category,"owner":row.owner,"status":row.status,"priority":row.priority,"description":row.description,"due_date":row.due_date,"archived":row.archived,"version":row.version,"created_at":row.created_at.isoformat(),"updated_at":row.updated_at.isoformat()}

@app.get("/api/health")
def health():
    return {"status":"ok","service":"permitpilot","version":"1.0.0"}

@app.get("/api/meta")
def meta():
    return {"name":"PermitPilot","entities":ENTITY_TYPES,"rules":RULES}

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    rows = db.scalars(select(Record).where(Record.archived == False)).all()
    statuses, types = {}, {}
    for row in rows:
        statuses[row.status] = statuses.get(row.status,0)+1
        types[row.entity_type] = types.get(row.entity_type,0)+1
    late = [r for r in rows if overdue(r)]
    return {"total_records":len(rows),"overdue":len(late),"by_status":statuses,"by_type":types,"attention":[{"id":r.id,"code":r.code,"name":r.name,"due_date":r.due_date} for r in late[:10]]}

@app.get("/api/records")
def records(entity_type: str|None=None, status: str|None=None, q: str|None=None, include_archived: bool=False, limit: int=Query(100,ge=1,le=500), offset: int=Query(0,ge=0), db: Session=Depends(get_db)):
    stmt=select(Record)
    if not include_archived: stmt=stmt.where(Record.archived == False)
    if entity_type: stmt=stmt.where(Record.entity_type==entity_type)
    if status: stmt=stmt.where(Record.status==status)
    if q:
        term=f"%{q.strip()}%"
        stmt=stmt.where(or_(Record.name.ilike(term),Record.code.ilike(term),Record.owner.ilike(term),Record.description.ilike(term)))
    return [serial(r) for r in db.scalars(stmt.order_by(desc(Record.updated_at)).limit(limit).offset(offset)).all()]

@app.post("/api/records",status_code=201)
def add_record(payload: RecordCreate, db: Session=Depends(get_db)):
    try: return serial(create_record(db,payload))
    except ValueError as exc: raise HTTPException(400,str(exc))

@app.get("/api/records/overdue")
@app.get("/api/queues/overdue")
def overdue_records(limit:int=Query(100,ge=1,le=500),db:Session=Depends(get_db)):
    rows=db.scalars(select(Record).where(Record.archived==False).order_by(Record.due_date,Record.id)).all()
    return [serial(x) for x in rows if overdue(x)][:limit]


@app.get("/api/records/{record_id}")
def get_record(record_id:int,db:Session=Depends(get_db)):
    row=db.get(Record,record_id)
    if not row: raise HTTPException(404,"Record not found")
    return serial(row)

@app.patch("/api/records/{record_id}")
def edit_record(record_id:int,payload:RecordUpdate,db:Session=Depends(get_db)):
    row=db.get(Record,record_id)
    if not row: raise HTTPException(404,"Record not found")
    return serial(update_record(db,row,payload))

@app.post("/api/records/{record_id}/transition")
def change_status(record_id:int,payload:Transition,db:Session=Depends(get_db)):
    row=db.get(Record,record_id)
    if not row: raise HTTPException(404,"Record not found")
    try: return serial(transition(db,row,payload.status,payload.actor,payload.note))
    except ValueError as exc: raise HTTPException(409,str(exc))

@app.post("/api/records/{record_id}/archive")
def archive(record_id:int,db:Session=Depends(get_db)):
    row=db.get(Record,record_id)
    if not row: raise HTTPException(404,"Record not found")
    row.archived=True; row.version+=1
    db.add(Activity(record_id=row.id,action="archived",details=f"Archived {row.code}"))
    db.commit()
    return {"success":True,"id":record_id}

@app.get("/api/activity")
def activity(limit:int=Query(50,ge=1,le=200),db:Session=Depends(get_db)):
    rows=db.scalars(select(Activity).order_by(desc(Activity.created_at)).limit(limit)).all()
    return [{"id":r.id,"record_id":r.record_id,"actor":r.actor,"action":r.action,"details":r.details,"created_at":r.created_at.isoformat()} for r in rows]

@app.get("/api/reports/export.csv")
def export_csv(db:Session=Depends(get_db)):
    rows=db.scalars(select(Record).where(Record.archived==False).order_by(Record.id)).all()
    out=io.StringIO(); writer=csv.writer(out)
    writer.writerow(["id","entity_type","code","name","category","owner","status","priority","due_date","description"])
    for r in rows: writer.writerow([r.id, *(spreadsheet_safe(value) for value in [r.entity_type,r.code,r.name,r.category,r.owner,r.status,r.priority,r.due_date,r.description])])
    out.seek(0)
    return StreamingResponse(iter([out.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=permitpilot-report.csv"})


@app.get("/api/records/{record_id}/comments")
def list_comments(record_id: int, db: Session = Depends(get_db)):
    if not db.get(Record, record_id):
        raise HTTPException(404, "Record not found")
    rows = db.scalars(select(Comment).where(Comment.record_id == record_id).order_by(Comment.created_at)).all()
    return [{"id":x.id,"record_id":x.record_id,"author":x.author,"body":x.body,"created_at":x.created_at.isoformat()} for x in rows]

@app.post("/api/records/{record_id}/comments", status_code=201)
def add_comment(record_id: int, payload: CommentCreate, db: Session = Depends(get_db)):
    if not db.get(Record, record_id):
        raise HTTPException(404, "Record not found")
    row = Comment(record_id=record_id, author=payload.author, body=payload.body.strip())
    db.add(row)
    db.add(Activity(record_id=record_id, actor=payload.author, action="commented", details="Added a record comment"))
    db.commit()
    db.refresh(row)
    return {"id":row.id,"record_id":row.record_id,"author":row.author,"body":row.body,"created_at":row.created_at.isoformat()}

@app.get("/api/records/{record_id}/timeline")
def record_timeline(record_id: int, db: Session = Depends(get_db)):
    if not db.get(Record, record_id):
        raise HTTPException(404, "Record not found")
    rows = db.scalars(select(Activity).where(Activity.record_id == record_id).order_by(desc(Activity.created_at))).all()
    return [{"id":x.id,"actor":x.actor,"action":x.action,"details":x.details,"created_at":x.created_at.isoformat()} for x in rows]

@app.post("/api/records/bulk-status")
def bulk_status(payload: BulkStatus, db: Session = Depends(get_db)):
    if len(set(payload.record_ids)) != len(payload.record_ids):
        raise HTTPException(400, "Duplicate record IDs are not allowed")
    rows = [db.get(Record, rid) for rid in payload.record_ids]
    if any(row is None for row in rows):
        raise HTTPException(404, "One or more records were not found")
    from .domain import validate_transition
    try:
        for row in rows:
            validate_transition(row.status, payload.status)
        for row in rows:
            before = row.status
            row.status = payload.status
            row.version += 1
            db.add(Activity(record_id=row.id, actor=payload.actor, action="bulk_status_changed",
                            details=f"{before} -> {payload.status}. {payload.note}"))
        db.commit()
    except ValueError as exc:
        db.rollback()
        raise HTTPException(409, str(exc))
    return {"updated":len(rows),"status":payload.status}

@app.get("/api/saved-filters")
def list_saved_filters(db: Session = Depends(get_db)):
    rows = db.scalars(select(SavedFilter).order_by(SavedFilter.name)).all()
    return [{"id":x.id,"name":x.name,"entity_type":x.entity_type,"status":x.status,"query":x.query} for x in rows]

@app.post("/api/saved-filters", status_code=201)
def create_saved_filter(payload: SavedFilterCreate, db: Session = Depends(get_db)):
    from sqlalchemy import func
    if db.scalar(select(SavedFilter).where(func.lower(SavedFilter.name) == payload.name.strip().lower())):
        raise HTTPException(400, "A filter with this name already exists")
    payload.name = payload.name.strip()
    row = SavedFilter(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id":row.id,"name":row.name,"entity_type":row.entity_type,"status":row.status,"query":row.query}

@app.delete("/api/saved-filters/{filter_id}")
def delete_saved_filter(filter_id: int, db: Session = Depends(get_db)):
    row = db.get(SavedFilter, filter_id)
    if not row:
        raise HTTPException(404, "Saved filter not found")
    db.delete(row)
    db.commit()
    return {"success":True}

@app.get("/api/notifications")
def list_notifications(unread_only: bool = False, db: Session = Depends(get_db)):
    stmt = select(Notification)
    if unread_only:
        stmt = stmt.where(Notification.read == False)
    rows = db.scalars(stmt.order_by(desc(Notification.created_at)).limit(100)).all()
    return [{"id":x.id,"title":x.title,"message":x.message,"read":x.read,"created_at":x.created_at.isoformat()} for x in rows]

@app.post("/api/notifications/{notification_id}/read")
def mark_notification_read(notification_id: int, db: Session = Depends(get_db)):
    row = db.get(Notification, notification_id)
    if not row:
        raise HTTPException(404, "Notification not found")
    row.read = True
    db.commit()
    return {"success":True}

@app.get("/api/reports/summary")
def report_summary(db: Session = Depends(get_db)):
    rows = db.scalars(select(Record).where(Record.archived == False)).all()
    return {"total":len(rows),"overdue":sum(1 for x in rows if overdue(x)),
            "high_priority":sum(1 for x in rows if x.priority in ("High","Critical")),
            "archived":len(db.scalars(select(Record).where(Record.archived == True)).all())}

@app.post("/api/reports/import.csv")
async def import_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Upload a .csv file")
    raw = await file.read()
    if len(raw) > 2_000_000:
        raise HTTPException(413, "CSV file must be 2 MB or smaller")
    try:
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        required = {"entity_type","code","name"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError("CSV must contain entity_type, code and name columns")
        created, errors = 0, []
        for line, item in enumerate(reader, start=2):
            try:
                payload = RecordCreate(**{key:item.get(key) or default for key,default in {
                    "entity_type":"","code":"","name":"","category":"General","owner":"Unassigned",
                    "status":"Open","priority":"Normal","description":"","due_date":None}.items()})
                create_record(db, payload)
                created += 1
            except Exception as exc:
                errors.append({"line":line,"error":str(exc)})
        return {"created":created,"errors":errors}
    except UnicodeDecodeError:
        raise HTTPException(400, "CSV must be UTF-8 encoded")



@app.post("/api/records/{record_id}/restore")
def restore_record(record_id:int,db:Session=Depends(get_db)):
    row=db.get(Record,record_id)
    if not row: raise HTTPException(404,"Record not found")
    changed=row.archived
    if changed:
        row.archived=False; row.version+=1
        db.add(Activity(record_id=row.id,action="restored",details=f"Restored {row.code}")); db.commit()
    return {"success":True,"changed":changed,"id":record_id}


@app.post("/api/records/bulk-archive")
def bulk_archive(ids:list[int],db:Session=Depends(get_db)):
    if not ids or len(ids)>100 or len(set(ids))!=len(ids): raise HTTPException(400,"Provide 1-100 unique record IDs")
    rows=[db.get(Record,x) for x in ids]
    if any(x is None for x in rows): raise HTTPException(404,"One or more records were not found")
    for x in rows:
        if not x.archived: x.archived=True; x.version+=1; db.add(Activity(record_id=x.id,action="archived",details=f"Bulk archived {x.code}"))
    db.commit(); return {"archived":len(rows)}


@app.post("/api/records/bulk-restore")
def bulk_restore(ids:list[int],db:Session=Depends(get_db)):
    if not ids or len(ids)>100 or len(set(ids))!=len(ids): raise HTTPException(400,"Provide 1-100 unique record IDs")
    rows=[db.get(Record,x) for x in ids]
    if any(x is None for x in rows): raise HTTPException(404,"One or more records were not found")
    changed=0
    for x in rows:
        if x.archived: x.archived=False; x.version+=1; changed+=1; db.add(Activity(record_id=x.id,action="restored",details=f"Bulk restored {x.code}"))
    db.commit(); return {"restored":changed}


@app.post("/api/notifications/read-all")
def mark_all_read(db:Session=Depends(get_db)):
    rows=db.scalars(select(Notification).where(Notification.read==False)).all()
    for row in rows: row.read=True
    db.commit(); return {"updated":len(rows)}


@app.get("/api/reports/owner-report")
@app.get("/api/reports/by-owner")
def by_owner(db:Session=Depends(get_db)):
    rows=db.scalars(select(Record).where(Record.archived==False)).all(); counts={}
    for x in rows: counts[x.owner]=counts.get(x.owner,0)+1
    return [{"owner":k,"count":counts[k]} for k in sorted(counts,key=str.casefold)]


@app.get("/api/reports/category-report")
@app.get("/api/reports/by-category")
def by_category(db:Session=Depends(get_db)):
    rows=db.scalars(select(Record).where(Record.archived==False)).all(); counts={}
    for x in rows: counts[x.category]=counts.get(x.category,0)+1
    return [{"category":k,"count":counts[k]} for k in sorted(counts,key=str.casefold)]


@app.get("/api/reports/priority-report")
@app.get("/api/reports/by-priority")
def by_priority(db:Session=Depends(get_db)):
    rows=db.scalars(select(Record).where(Record.archived==False)).all(); counts={}
    for x in rows: counts[x.priority]=counts.get(x.priority,0)+1
    return [{"priority":k,"count":counts[k]} for k in sorted(counts)]


@app.get("/api/reports/status-report")
@app.get("/api/reports/by-status")
def by_status(db:Session=Depends(get_db)):
    rows=db.scalars(select(Record).where(Record.archived==False)).all(); counts={}
    for x in rows: counts[x.status]=counts.get(x.status,0)+1
    return [{"status":k,"count":counts[k]} for k in sorted(counts)]


@app.get("/api/reports/entity-type-report")
@app.get("/api/reports/by-entity-type")
def by_entity_type(db:Session=Depends(get_db)):
    rows=db.scalars(select(Record).where(Record.archived==False)).all(); counts={}
    for x in rows: counts[x.entity_type]=counts.get(x.entity_type,0)+1
    return [{"entity_type":k,"count":counts[k]} for k in sorted(counts)]


@app.get("/api/reports/export.json")
def export_json(include_archived:bool=False,db:Session=Depends(get_db)):
    stmt=select(Record)
    if not include_archived: stmt=stmt.where(Record.archived==False)
    rows=db.scalars(stmt.order_by(Record.id)).all()
    return {"count":len(rows),"records":[serial(x) for x in rows]}


@app.get("/api/reports/import-template.csv")
def import_template():
    out=io.StringIO(); writer=csv.writer(out)
    writer.writerow(["entity_type","code","name","category","owner","status","priority","description","due_date"])
    return StreamingResponse(iter([out.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=permitpilot-import-template.csv"})


@app.post("/api/records/{record_id}/duplicate",status_code=201)
def duplicate_record(record_id:int,code:str=Query(...,min_length=2,max_length=40),db:Session=Depends(get_db)):
    row=db.get(Record,record_id)
    if not row: raise HTTPException(404,"Record not found")
    if row.archived: raise HTTPException(409,"Archived records cannot be duplicated")
    payload=RecordCreate(entity_type=row.entity_type,code=code.strip(),name=f"{row.name} (copy)",category=row.category,owner=row.owner,status="Open",priority=row.priority,description=row.description,due_date=row.due_date)
    try: return serial(create_record(db,payload))
    except ValueError as exc: raise HTTPException(400,str(exc))


@app.delete("/api/records/{record_id}/comments/{comment_id}")
def delete_comment(record_id:int,comment_id:int,db:Session=Depends(get_db)):
    row=db.get(Comment,comment_id)
    if not row or row.record_id!=record_id: raise HTTPException(404,"Comment not found")
    db.delete(row); db.add(Activity(record_id=record_id,action="comment_deleted",details=f"Deleted comment {comment_id}")); db.commit()
    return {"success":True,"id":comment_id}


@app.put("/api/records/{record_id}/comments/{comment_id}")
def edit_comment(record_id:int,comment_id:int,payload:CommentCreate,db:Session=Depends(get_db)):
    row=db.get(Comment,comment_id)
    if not row or row.record_id!=record_id: raise HTTPException(404,"Comment not found")
    row.author=payload.author.strip(); row.body=payload.body.strip()
    db.add(Activity(record_id=record_id,actor=row.author,action="comment_updated",details=f"Updated comment {comment_id}")); db.commit(); db.refresh(row)
    return {"id":row.id,"record_id":row.record_id,"author":row.author,"body":row.body,"created_at":row.created_at.isoformat()}


@app.put("/api/saved-filters/{filter_id}")
def update_saved_filter(filter_id:int,payload:SavedFilterCreate,db:Session=Depends(get_db)):
    row=db.get(SavedFilter,filter_id)
    if not row: raise HTTPException(404,"Saved filter not found")
    duplicate=db.scalar(select(SavedFilter).where(SavedFilter.name==payload.name,SavedFilter.id!=filter_id))
    if duplicate: raise HTTPException(400,"A filter with this name already exists")
    for k,v in payload.model_dump().items(): setattr(row,k,v)
    db.commit(); db.refresh(row)
    return {"id":row.id,"name":row.name,"entity_type":row.entity_type,"status":row.status,"query":row.query}


@app.get("/api/records/suggestions")
@app.get("/api/search/suggestions")
def record_suggestions(q:str=Query(...,min_length=2,max_length=100),limit:int=Query(8,ge=1,le=20),db:Session=Depends(get_db)):
    term=f"%{q.strip()}%"
    rows=db.scalars(select(Record).where(Record.archived==False,or_(Record.name.ilike(term),Record.code.ilike(term))).order_by(Record.name).limit(limit)).all()
    return [{"id":x.id,"code":x.code,"name":x.name,"entity_type":x.entity_type} for x in rows]


@app.get("/api/health/database")
def database_diagnostics(db:Session=Depends(get_db)):
    try:
        db.execute(select(1)).scalar_one()
        from sqlalchemy import func
        total=db.scalar(select(func.count()).select_from(Record)) or 0
        return {"status":"ok","database":"connected","record_count":total}
    except Exception:
        db.rollback(); raise HTTPException(503,"Database health check failed")


@app.get("/api/notifications/unread-count")
def unread_notification_count(db:Session=Depends(get_db)):
    from sqlalchemy import func
    count=db.scalar(select(func.count()).select_from(Notification).where(Notification.read==False)) or 0
    return {"unread":count}
