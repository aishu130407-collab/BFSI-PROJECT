from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.websocket.manager import manager

router = APIRouter(prefix="/ws", tags=["websockets"])

@router.websocket("/notifications")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, listen for client messages if any
            data = await websocket.receive_text()
            # Respond or broadcast
            await manager.broadcast({"type": "info", "title": "Client Broadcast", "message": data, "time": "Just now"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

