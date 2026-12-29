from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Comment, Activity

router = APIRouter(prefix="/api/comments", tags=["comments"])

class BulkDeleteComments(BaseModel):
    comment_ids: list[int] = Field(min_length=1, max_length=100)
    actor: str = Field(default="Demo Operator", min_length=1, max_length=120)

@router.post("/delete-selected")
def delete_selected_comments(payload: BulkDeleteComments, db: Session = Depends(get_db)):
    if len(set(payload.comment_ids)) != len(payload.comment_ids):
        raise HTTPException(400, "Duplicate comment IDs are not allowed")
    rows = [db.get(Comment, cid) for cid in payload.comment_ids]
    if any(row is None for row in rows):
        raise HTTPException(404, "One or more comments were not found")
    for row in rows:
        db.add(Activity(record_id=row.record_id, actor=payload.actor.strip(), action="comment_deleted",
                        details=f"Deleted comment {row.id}"))
        db.delete(row)
    db.commit()
    return {"deleted": len(rows)}
