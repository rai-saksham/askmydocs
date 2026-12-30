from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.main import app, get_store


def test_health_and_empty_index():
    app.dependency_overrides[get_store] = lambda: SimpleNamespace(ids=[])
    client = TestClient(app)
    assert client.get("/health").json() == {"status": "ok"}
    assert client.post("/ask", json={"question": "hello?"}).status_code == 409
    app.dependency_overrides.clear()
