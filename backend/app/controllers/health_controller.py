from fastapi import APIRouter, Request

from app.core.exceptions import AppError
from app.models.response_model import ApiResponse

router = APIRouter(tags=["health"])


@router.get("/health")
async def health(request: Request) -> ApiResponse:
    if not await request.app.state.database.is_healthy():
        raise AppError("Database unavailable", status_code=503, code="DATABASE_UNAVAILABLE")
    return ApiResponse(message="Healthy", data={"database": "ok"})
