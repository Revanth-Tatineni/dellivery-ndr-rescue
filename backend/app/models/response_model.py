from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    code: str
    message: str
    field: str | None = None


class ApiResponse(BaseModel):
    """The single response format for every endpoint except the eval hooks."""

    status: int = 200
    message: str = "Success"
    errors: list[ErrorDetail] = Field(default_factory=list)
    data: Any = None
