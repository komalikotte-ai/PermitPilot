from fastapi import APIRouter,Depends
from sqlalchemy import select,func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Comment,Record
router=APIRouter(tags=["Comments"])
@router.get("/api/comments/summary")
def comment_summary(db:Session=Depends(get_db)):
 total=db.scalar(select(func.count()).select_from(Comment)) or 0
 rows=db.execute(select(Comment.record_id,func.count(Comment.id)).group_by(Comment.record_id).order_by(func.count(Comment.id).desc())).all()
 return {"total_comments":total,"records_with_comments":len(rows),"top_commented_records":[{"record_id":rid,"comment_count":count} for rid,count in rows[:10]]}
