from fastapi import APIRouter,Depends,Query
from sqlalchemy import select,desc
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Comment
router=APIRouter(tags=["Comments"])
@router.get("/api/comments/search")
def search_comments(q:str=Query(min_length=1,max_length=150),limit:int=Query(50,ge=1,le=200),db:Session=Depends(get_db)):
 rows=db.scalars(select(Comment).where(Comment.body.ilike(f"%{q.strip()}%")).order_by(desc(Comment.created_at)).limit(limit)).all()
 return [{"id":r.id,"record_id":r.record_id,"author":r.author,"body":r.body,"created_at":r.created_at.isoformat()} for r in rows]
