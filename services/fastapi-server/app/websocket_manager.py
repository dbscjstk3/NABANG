# app/websocket_manager.py
import json
import asyncio
from typing import List, Any
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        async with self._lock:
            self.active_connections.append(websocket)
        print(f"[WebSocket] 새로운 연결 확인, total: {len(self.active_connections)}")
        
    def disconnect(self, websocket: WebSocket):
        # disconnect는 FastAPI 수명주기에서 자주 호출되니 락 없이도 안전하게
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            print(f"[WebSocket] 연결 종료, total: {len(self.active_connections)}")
            
    async def send_personal_message(self, message: str, websocket: WebSocket):
        try:
            await websocket.send_text(message)
        except Exception as e:
            print("f[WebSocket] 개인 메시지 수신 에러: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: str):
        if not self.active_connections:
            return
        disconnected = []
        for connection in list(self.active_connections):
            try:
                await connection.send_text(message)
            except Exception as e:
                print(f"[WebSocket] Broadcasting 에러: {e}")
                disconnected.append(connection)
        for conn in disconnected:
            self.disconnect(conn)
    
    async def broadcast_json(self, data: dict):
        # 한글 깨짐 방지
        message = json.dumps(data, ensure_ascii=False)
        await self.broadcast(message)

manager = ConnectionManager()
