from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Comment, Activity

router = APIRouter(prefix="/api/comments", tags=["comments"])

class CommentUpdate(BaseModel):
    body: str = Field(min_length=1, max_length=4000)
    editor: str = Field(default="Demo Operator", min_length=1, max_length=120)

    @field_validator("body")
    @classmethod
    def non_blank(cls, value):
        if not value.strip():
            raise ValueError("Comment body cannot be blank")
        return value.strip()

@router.patch("/{comment_id}")
def update_comment(comment_id: int, payload: CommentUpdate, db: Session = Depends(get_db)):
    row = db.get(Comment, comment_id)
    if row is None:
        raise HTTPException(404, "Comment not found")
    row.body = payload.body
    db.add(Activity(record_id=row.record_id, actor=payload.editor.strip(), action="comment_edited",
                    details=f"Edited comment {row.id}"))
    db.commit()
    db.refresh(row)
    return {"id": row.id, "record_id": row.record_id, "author": row.author,
            "body": row.body, "created_at": row.created_at.isoformat()}
