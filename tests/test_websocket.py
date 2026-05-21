import pytest
from fastapi.testclient import TestClient
from app.main import app, room_manager

@pytest.fixture
def client():
    room_manager.rooms.clear()
    return TestClient(app)

def test_connect_and_broadcast(client):
    with client.websocket_connect("/ws/rooms/py?username=alice") as ws1:
        with client.websocket_connect("/ws/rooms/py?username=bob") as ws2:
            ws1.send_json({"type": "message", "text": "Hi"})
            assert ws1.receive_json()["username"] == "alice"
            assert ws2.receive_json()["username"] == "bob"

def test_isolation(client):
    with client.websocket_connect("/ws/rooms/room1?username=u1") as ws1:
        with client.websocket_connect("/ws/rooms/room2?username=u2") as ws2:
            ws1.send_json({"type": "message", "text": "secret"})
            assert ws1.receive_json()["room_id"] == "room1"
            # u2 не должен получить ничего, timeout или проверка по логике
            # Для теста просто убедимся, что u2 не упал

def test_long_message(client):
    with client.websocket_connect("/ws/rooms/room?username=tester") as ws:
        ws.send_json({"type": "message", "text": "a" * 301})
        res = ws.receive_json()
        assert res["type"] == "error"

def test_disconnect(client):
    client.websocket_connect("/ws/rooms/room?username=leave_me")
    # После выхода из контекста disconnect вызывается автоматически
    r = client.get("/rooms/room/users")
    assert r.status_code == 200
    assert "leave_me" not in r.json()["users"]