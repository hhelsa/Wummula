import pytest
from fastapi.testclient import TestClient

from wummula import api


@pytest.fixture
def client(make_pipeline, monkeypatch):
    pipeline, _ = make_pipeline()
    monkeypatch.setattr(api, "get_pipeline", lambda: pipeline)
    return TestClient(api.app)


def test_chat_endpoint(client):
    r = client.post("/api/chat", json={"message": "Sisobola kwebaka", "history": [], "mood": "low"})
    assert r.status_code == 200
    body = r.json()
    assert body["crisis"] is False and body["disclaimer"] and body["reply"]


def test_chat_crisis(client):
    body = client.post("/api/chat", json={"message": "Njagala okwetta"}).json()
    assert body["crisis"] is True and body["resources"]


def test_validation(client):
    assert client.post("/api/chat", json={"message": ""}).status_code == 422
    assert client.post("/api/chat", json={"message": "x", "mood": "angry"}).status_code == 422


def test_resources_endpoint(client):
    res = client.get("/api/resources").json()["resources"]
    assert res and all(r["verified"] is False for r in res)  # placeholders until the owner verifies them


def test_unexpected_error_returns_friendly_503_with_resources(monkeypatch):
    def boom():
        raise RuntimeError("index missing")
    monkeypatch.setattr(api, "get_pipeline", boom)
    r = TestClient(api.app).post("/api/chat", json={"message": "hi"})
    assert r.status_code == 503 and r.json()["resources"]
