from fastapi import APIRouter

from app.modules.plt.schemas import HealthResponse

router = APIRouter()


# Not part of the approved API contract (docs/04-specs/api/openapi.yaml): kept out of the schema.
# Deliberately unauthenticated and core, so no require(...): the one allow-listed route.
# nosemgrep: route-without-require
@router.get("/health", response_model=HealthResponse, include_in_schema=False)
def health() -> HealthResponse:
    return HealthResponse(status="ok")
