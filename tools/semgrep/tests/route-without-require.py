# Test cases for the rule route-without-require (W1-S0-09). Not application code; never run.
from fastapi import APIRouter, Depends

router = APIRouter()


# ruleid: route-without-require
@router.get("/bare")
def bare():
    return {}


# ruleid: route-without-require
@router.post("/bare-async")
async def bare_async(body: dict):
    return body


# ruleid: route-without-require
@router.delete("/other-dependency", dependencies=[Depends(get_db)])
def other_dependency():
    return {}


# ok: route-without-require
@router.get("/ok-param")
def ok_param(_=Depends(require("fin.invoice.read"))):
    return {}


# ok: route-without-require
@router.post("/ok-async-param")
async def ok_async_param(body: dict, _=Depends(require("fin.demand_run.approve"))):
    return body


# ok: route-without-require
@router.get("/ok-decorator", dependencies=[Depends(require("plt.member.read"))])
def ok_decorator():
    return {}


# ok: route-without-require
def not_a_route():
    return {}
