import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import task_storage

@pytest.fixture
def client():
    task_storage.clear()
    return TestClient(app)

def test_create_task_success(client):
    r = client.post("/tasks", json={"title": "Test", "priority": 3}, headers={"X-User-Id": "5"})
    assert r.status_code == 201
    assert r.json()["owner_id"] == 5

def test_title_too_short(client):
    r = client.post("/tasks", json={"title": "ab", "priority": 1}, headers={"X-User-Id": "5"})
    assert r.status_code == 422

def test_no_user_header(client):
    r = client.post("/tasks", json={"title": "Valid", "priority": 1})
    assert r.status_code == 401

def test_filter_and_isolation(client):
    client.post("/tasks", json={"title": "Own", "status": "done", "priority": 2}, headers={"X-User-Id": "1"})
    client.post("/tasks", json={"title": "Other", "status": "todo", "priority": 4}, headers={"X-User-Id": "2"})
    r = client.get("/tasks?status=done&min_priority=1", headers={"X-User-Id": "1"})
    assert len(r.json()) == 1
    assert r.json()[0]["title"] == "Own"

def test_update_status(client):
    r = client.post("/tasks", json={"title": "Task", "priority": 2}, headers={"X-User-Id": "1"})
    tid = r.json()["id"]
    r = client.patch(f"/tasks/{tid}/status", json={"status": "done"}, headers={"X-User-Id": "1"})
    assert r.status_code == 200
    assert r.json()["status"] == "done"

def test_delete_and_404(client):
    r = client.post("/tasks", json={"title": "Del", "priority": 1}, headers={"X-User-Id": "1"})
    tid = r.json()["id"]
    assert client.delete(f"/tasks/{tid}", headers={"X-User-Id": "1"}).status_code == 204
    assert client.get(f"/tasks/{tid}", headers={"X-User-Id": "1"}).status_code == 404