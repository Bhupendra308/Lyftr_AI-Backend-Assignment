from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_messages_pagination():
    res = client.get("/messages?limit=1&offset=0")
    assert res.status_code == 200

    data = res.json()
    assert "data" in data
    assert "total" in data
    assert data["limit"] == 1
    assert data["offset"] == 0

def test_messages_filter_by_from():
    res = client.get("/messages?from=+911111111111")
    assert res.status_code == 200

def test_messages_search_q():
    res = client.get("/messages?q=hello")
    assert res.status_code == 200
