import pytest
from fastapi.testclient import TestClient

from app.main import app


class StubDatabase:
    def __init__(self, healthy):
        self.healthy = healthy

    async def is_healthy(self):
        return self.healthy

    async def close(self):
        pass


@pytest.mark.parametrize(("healthy", "status"), [(True, 200), (False, 503)])
def test_health_reflects_database_state(healthy, status):
    app.state.database = StubDatabase(healthy)
    response = TestClient(app).get("/health")
    assert response.status_code == status
    assert response.json()["status"] == status
