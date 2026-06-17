from __future__ import annotations

from typing import Dict, List

from fastapi import WebSocket


class WebSocketManager:
    def __init__(self):
        self.connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, session_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.connections.setdefault(session_id, []).append(websocket)

    def disconnect(self, session_id: str, websocket: WebSocket) -> None:
        if session_id in self.connections:
            self.connections[session_id] = [ws for ws in self.connections[session_id] if ws is not websocket]

    async def send_progress(self, session_id: str, stage: str, progress: int, message: str, result=None) -> None:
        payload = {"stage": stage, "progress": progress, "message": message}
        if result is not None:
            payload["result"] = result
        for websocket in self.connections.get(session_id, []):
            await websocket.send_json(payload)


manager = WebSocketManager()
