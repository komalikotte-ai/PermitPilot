from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Comment, Record, Activity

router = APIRouter(tags=["Comments"])

@router.delete("/api/comments/{comment_id}")
def delete_comment(comment_id: int, actor: str = Query("Demo Operator", min_length=1, max_length=120), db: Session = Depends(get_db)):
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(404, "Comment not found")
    record = db.get(Record, comment.record_id)
    if record is None:
        raise HTTPException(409, "Comment is attached to a missing record")
    db.add(Activity(record_id=record.id, actor=actor.strip(), action="comment_deleted", details=f"Deleted comment {comment.id}"))
    db.delete(comment)
    db.commit()
    return {"success": True, "id": comment_id, "record_id": record.id}
