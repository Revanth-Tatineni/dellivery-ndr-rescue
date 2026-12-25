import logging
from collections.abc import Mapping
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core.exceptions import AppError
from app.models.response_model import ApiResponse, ErrorDetail

logger = logging.getLogger(__name__)


def error_response(
    status: int,
    message: str,
    errors: list[ErrorDetail],
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    body = ApiResponse(status=status, message=message, errors=errors)
    return JSONResponse(body.model_dump(), status_code=status, headers=headers)


async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    logger.warning("app error", extra={"code": exc.code, "status_code": exc.status_code})
    return error_response(
        exc.status_code, exc.message, [ErrorDetail(code=exc.code, message=exc.message)]
    )


async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
    """Covers framework errors too, such as 404 for unknown routes and 405."""
    message = str(exc.detail)
    code = HTTPStatus(exc.status_code).name
    return error_response(
        exc.status_code, message, [ErrorDetail(code=code, message=message)], exc.headers
    )


async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = [
        ErrorDetail(
            code="VALIDATION_ERROR",
            message=error["msg"],
            field=".".join(str(part) for part in error["loc"]),
        )
        for error in exc.errors()
    ]
    return error_response(422, "Validation failed", errors)


async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    # Starlette re-raises after this response, so uvicorn logs the stack trace.
    message = "Internal server error"
    return error_response(
        500, message, [ErrorDetail(code="INTERNAL_SERVER_ERROR", message=message)]
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(HTTPException, handle_http_exception)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(Exception, handle_unexpected_error)
