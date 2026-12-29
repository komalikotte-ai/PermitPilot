from fastapi import APIRouter,Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Record
router=APIRouter(tags=["Analytics"])
@router.get("/api/analytics/owner-category-matrix")
def owner_category_matrix(db:Session=Depends(get_db)):
 rows=db.scalars(select(Record).where(Record.archived==False)).all(); matrix={}
 for r in rows:
  matrix.setdefault(r.owner,{})[r.category]=matrix.setdefault(r.owner,{}).get(r.category,0)+1
 return {"owners":[{"owner":owner,"categories":counts,"total":sum(counts.values())} for owner,counts in sorted(matrix.items(),key=lambda x:x[0].lower())]}
