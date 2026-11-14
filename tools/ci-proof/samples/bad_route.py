# Deliberately bad sample for tools/ci-proof (never imported). Breaks: route-without-require.
from fastapi import APIRouter

router = APIRouter()


@router.get("/members")
def members():
    return []
