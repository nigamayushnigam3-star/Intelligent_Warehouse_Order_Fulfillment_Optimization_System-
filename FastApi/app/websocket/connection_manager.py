# WEBSOCKET CONNECTION MANAGER
# Yeh class saari active WebSocket connections
# manage karti hai.
# Jab koi browser connect karta hai:
#   → connection list mein add hota hai
# Jab koi disconnect karta hai:
#   → list se remove hota hai
#
# Jab order event aata hai:
#   → saare connected clients ko broadcast karo
# =============================================

from fastapi import WebSocket
import json

class ConnectionManager:

    def __init__(self):
        # Saare active connections ki list
        # List of WebSocket objects
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        # """Naya client connect hua — accept karo aur list mein add karo."""
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"[WS] Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """Client disconnect hua — list se remove karo."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        print(f"[WS] Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, data: dict):
        """
        Saare connected clients ko message bhejo.
        Agar koi client disconnect ho chuka hai to silently remove karo.
        """
        message = json.dumps(data)
        dead_connections = []

        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                # Client disconnect ho gaya — mark for removal
                dead_connections.append(connection)

        # Dead connections remove karo
        for dead in dead_connections:
            self.disconnect(dead)

    async def send_to_one(self, websocket: WebSocket, data: dict):
        """Sirf ek specific client ko message bhejo."""
        try:
            await websocket.send_text(json.dumps(data))
        except Exception:
            self.disconnect(websocket)

    @property
    def connection_count(self) -> int:
        return len(self.active_connections)


# Global instance — poori app mein ek hi manager
manager = ConnectionManager()
