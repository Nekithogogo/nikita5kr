from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Header, HTTPException, Depends
from fastapi.responses import JSONResponse
from app.routers import tasks, users, admin
from app.dependencies import get_current_user
import os

# Импортируем менеджер комнат из того же файла или вынесем в отдельный модуль.
# Для простоты оставим здесь же, но в реальном проекте лучше в websockets.py
class RoomManager:
    def __init__(self): self.rooms: dict[str, dict[str, WebSocket]] = {}
    def connect(self, room_id, username, ws):
        self.rooms.setdefault(room_id, {})
        self.rooms[room_id][username] = ws
        self.broadcast(room_id, {"type": "system", "text": f"{username} connected"})
    def disconnect(self, room_id, username):
        if room_id in self.rooms and username in self.rooms[room_id]:
            del self.rooms[room_id][username]
            self.broadcast(room_id, {"type": "system", "text": f"{username} disconnected"})
            if not self.rooms[room_id]: del self.rooms[room_id]
    def broadcast(self, room_id, payload):
        if room_id not in self.rooms: return
        for user, ws in list(self.rooms[room_id].items()):
            try:
                if payload.get("type") == "message":
                    ws.send_json({**payload, "room_id": room_id, "username": user})
                else:
                    ws.send_json(payload)
            except: pass
    def get_users(self, room_id): return list(self.rooms.get(room_id, {}).keys())

room_manager = RoomManager()

app = FastAPI(title="FastAPI KR5")
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)

@app.get("/health")
def health_check():
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}

@app.get("/rooms/{room_id}/users")
def get_room_users(room_id: str):
    return {"room_id": room_id, "users": room_manager.get_users(room_id)}

@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(websocket: WebSocket, room_id: str):
    username = websocket.query_params.get("username", "").strip()
    if not username:
        await websocket.accept()
        await websocket.close(code=1008)
        return

    await websocket.accept()
    room_manager.connect(room_id, username, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "message":
                text = data.get("text", "")
                if len(text) > 300:
                    await websocket.send_json({"type": "error", "detail": "Message is too long"})
                    continue
                room_manager.broadcast(room_id, {"type": "message", "text": text})
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, username)