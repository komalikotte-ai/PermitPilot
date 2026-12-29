from fastapi import APIRouter
from ..domain import RULES
router=APIRouter(tags=["Workflow"])
@router.get("/api/workflow/transition-rules")
def transition_rules(): return {"rules":RULES,"terminal_statuses":["Approved","Rejected","Closed"]}
