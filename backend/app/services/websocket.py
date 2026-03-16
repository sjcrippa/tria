"""WebSocket manager for real-time updates to the frontend."""

from fastapi import WebSocket
import json
import asyncio


class ConnectionManager:
    """Manages WebSocket connections and broadcasts."""

    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, channel: str = "general"):
        await websocket.accept()
        if channel not in self.active_connections:
            self.active_connections[channel] = []
        self.active_connections[channel].append(websocket)

    def disconnect(self, websocket: WebSocket, channel: str = "general"):
        if channel in self.active_connections:
            self.active_connections[channel] = [
                ws for ws in self.active_connections[channel] if ws != websocket
            ]

    async def send_personal(self, websocket: WebSocket, data: dict):
        await websocket.send_text(json.dumps(data))

    async def broadcast(self, channel: str, data: dict):
        """Broadcast message to all connections on a channel."""
        if channel not in self.active_connections:
            return

        message = json.dumps(data)
        disconnected = []

        for ws in self.active_connections[channel]:
            try:
                await ws.send_text(message)
            except Exception:
                disconnected.append(ws)

        # Clean up disconnected clients
        for ws in disconnected:
            self.disconnect(ws, channel)

    async def broadcast_all(self, data: dict):
        """Broadcast to all channels."""
        for channel in list(self.active_connections.keys()):
            await self.broadcast(channel, data)


# Singleton instance
manager = ConnectionManager()
