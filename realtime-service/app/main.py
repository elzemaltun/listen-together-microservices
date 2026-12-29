"""
Endpoint for WebSocket connections to the server. This is where clients can connect
to receive real-time updates about rooms.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.connections import ConnectionManager

app = FastAPI(title="Realtime Service")
manager = ConnectionManager()


@app.websocket("/live/{code}")
async def live(websocket: WebSocket, code: str) -> None:
    await manager.connect(code, websocket)

    # Keep the connection open until the tab closes
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(code, websocket)

@app.post("/rooms/{code}/changed") # room-service calls this
async def room_changed(code: str, message: dict) -> None:
    await manager.broadcast(code, message)