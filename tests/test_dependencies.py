import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import task_storage

@pytest.fixture
def client():
    task_storage.clear()
    return TestClient(app)

def test_users_me(client):
    r = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert r.json() == {"id": 10, "role": "user"}

def test_admin_stats_forbidden(client):
    r = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert r.status_code == 403

def test_admin_stats_success(client):
    client.post("/tasks", json={"title":"T1","priority":1}, headers={"X-User-Id":"1"})
    client.post("/tasks", json={"title":"T2","priority":2,"status":"done"}, headers={"X-User-Id":"1"})
    r = client.get("/admin/stats", headers={"X-User-Id":"1", "X-User-Role":"admin"})
    assert r.json()["total_tasks"] == 2
    assert r.json()["by_status"]["todo"] == 1

def test_admin_delete_any_task(client):
    client.post("/tasks", json={"title":"T","priority":1}, headers={"X-User-Id":"99"})
    r = client.delete("/admin/tasks/1", headers={"X-User-Id":"1", "X-User-Role":"admin"})
    assert r.status_code == 204