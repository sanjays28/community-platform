# Good sample for tools/ci-proof (never imported): passes every project rule.
from fastapi import APIRouter, Depends

router = APIRouter()
LOCAL = "SET LOCAL app.society_id = '1'"
CONFIG = "SELECT set_config('app.society_id', :id, true)"
total_paise: int = 0


@router.get("/members")
def members(_=Depends(require("plt.member.read"))):
    return []
