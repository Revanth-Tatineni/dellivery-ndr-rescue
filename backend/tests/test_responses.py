import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.core.exception_handlers import register_exception_handlers
from app.core.exceptions import AppError
from app.core.request_context import RequestContextMiddleware


class Body(BaseModel):
    count: int


@pytest.fixture
def client():
    app = FastAPI()
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)

    @app.get("/app-error")
    async def app_error():
        raise AppError("Not allowed", status_code=403, code="FORBIDDEN")

    @app.get("/crash")
    async def crash():
        raise RuntimeError("secret detail")

    @app.post("/body")
    async def body(payload: Body):
        return payload

    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize(
    ("method", "path", "status", "code"),
    [
        ("GET", "/app-error", 403, "FORBIDDEN"),
        ("GET", "/missing", 404, "NOT_FOUND"),
        ("DELETE", "/crash", 405, "METHOD_NOT_ALLOWED"),
        ("GET", "/crash", 500, "INTERNAL_SERVER_ERROR"),
    ],
)
def test_errors_use_the_standard_format(client, method, path, status, code):
    response = client.request(method, path)
    body = response.json()
    assert response.status_code == status
    assert set(body) == {"status", "message", "errors", "data"}
    assert body["status"] == status
    assert body["errors"][0]["code"] == code
    assert "secret detail" not in response.text


def test_validation_error_names_the_field_without_echoing_input(client):
    response = client.post("/body", json={"count": "9167021521x"})
    assert response.status_code == 422
    assert response.json()["errors"][0]["field"] == "body.count"
    assert "9167021521" not in response.text


def test_responses_carry_a_request_id(client):
    assert client.get("/missing").headers["X-Request-ID"]
