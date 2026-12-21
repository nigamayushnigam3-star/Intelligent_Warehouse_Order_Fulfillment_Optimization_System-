from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.websocket.connection_manager import manager

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws/orders")
async def websocket_orders(websocket: WebSocket):
    """
    Main WebSocket endpoint.
    Har connected client yahan connect hota hai.
    """
    await manager.connect(websocket)

    try:
        # Welcome message bhejo
        await manager.send_to_one(websocket, {
            "type":    "connected",
            "message": "Connected to WareFlow order events",
            "clients": manager.connection_count
        })

        # Connection open rakho — client disconnect hone tak
        while True:
            # Client se koi message aaye to receive karo
            # (ping/pong ya custom messages)
            data = await websocket.receive_text()

            # Client ne ping bheja? Pong bhejo
            if data == "ping":
                await manager.send_to_one(websocket, {
                    "type": "pong",
                    "message": "pong"
                })

    except WebSocketDisconnect:
        # Client disconnect ho gaya — cleanup
        manager.disconnect(websocket)
