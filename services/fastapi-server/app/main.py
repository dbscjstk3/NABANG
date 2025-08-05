# app/main.py

import asyncio
import json
import logging
from datetime import datetime
import uvicorn
from typing import Optional, Dict, Any
from enum import Enum

import redis.asyncio as redis 
from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
import jwt

from app_config import settings
from redis_stream_consumer import RedisStreamReader
from websocket_manager import manager
from mqtt_listener_manager import mqtt_manager
from redis_publisher import publish_to_redis
from mongo_transfer import mongo_transfer
from aggregator import aggregator
from realtime_api import router as realtime_router
from ranking_api import router as ranking_router

# ---------- 로깅 설정 ----------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("fastapi-server")

# FastAPI 앱 생성
app = FastAPI(title="FastAPI Server", version="1.0.0")
api_router = APIRouter(prefix="/api/fastapi") # 루트 프리픽스

# CORS 설정 (Spring Boot 서버와 클라이언트 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
        
# JWT        
security = HTTPBearer()

class Role(Enum):
    USER = "USER"
    ADMIN = "ADMIN"

class JWTValidator:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.algorithm = settings.ALGORITHM

    def validate_token(self, token: str) -> bool:
        try:
            jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return True
        except jwt.ExpiredSignatureError:
            return False
        except jwt.InvalidTokenError:
            return False
        except Exception:
            return False

    def extract_email(self, token: str) -> Optional[str]:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload.get("sub")
        except Exception:
            return None

    def extract_role(self, token: str) -> Optional[Role]:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            role_str = payload.get("role")
            if role_str:
                return Role(role_str)
            return None
        except Exception:
            return None

jwt_validator = JWTValidator(settings.SECRET_KEY)

# 의존성: JWT 토큰 검증
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if not jwt_validator.validate_token(token):
        raise HTTPException(status_code=401, detail="Invalid token")

    email = jwt_validator.extract_email(token)
    role = jwt_validator.extract_role(token)

    if not email:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    return {"email": email, "role": role.value if role else None}

# 관리자 권한 확인
def get_admin_user(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# Redis Stream Reader
stream_reader = RedisStreamReader(
    redis_host=getattr(settings, "REDIS_HOST", "localhost"),
    redis_port=int(getattr(settings, "REDIS_PORT", 6379)),
    stream_key=getattr(settings, "REDIS_STREAM_KEY", "mystream")
)

# ------------시작 이벤트--------------------
@app.on_event("startup")
async def start_mongo_transfer():
    # 백그라운드에서 Redis -> MongoDB 이관 루프 실행
    asyncio.create_task(mongo_transfer.transfer_loop())
    # 시간별/일별 집계 루프 실행
    asyncio.create_task(aggregator.start())
    logger.info("✅ Background tasks started")


# Shutdown cleanup
@app.on_event("shutdown")
async def on_shutdown():
    await stream_reader.stop()
    if getattr(mqtt_manager, "is_running", False):
        await mqtt_manager.stop()

# ---------- 엔드포인트 ----------
@api_router.get("/health")
def health_check():
    return JSONResponse(content={"status": "ok"})

# 간단한 테스트 엔드포인트
@api_router.post("/test/simple")
async def simple_test(message: str):
    return {
        "success": True,
        "message": "Test endpoint working",
        "input": message
    }

# HTTP 직접 요청으로 Claude API 테스트
@api_router.post("/test/claude/http")
async def test_claude_http(message: str):
    """
    HTTP 요청으로 직접 Claude API 호출 (anthropic 라이브러리 없이)
    """
    import httpx
    from app_config import settings
    
    url = settings.CLAUDE_BASE_URL
    headers = {
        "Content-Type": "application/json",
        "x-api-key": settings.GMS_KEY,
        "anthropic-version": "2023-06-01"
    }
    
    payload = {
        "model": "claude-3-7-sonnet-latest",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": message
            }
        ]
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            
            result = response.json()
            
            return {
                "success": True,
                "method": "HTTP Direct",
                "input": message,
                "response": result["content"][0]["text"],
                "model": result["model"],
                "usage": result["usage"],
                "raw_response": result
            }
            
    except Exception as e:
        return {
            "success": False,
            "method": "HTTP Direct",
            "error": str(e),
            "input": message
        }

@api_router.post("/test/claude/requests") 
async def test_claude_requests(message: str):
    """
    requests 라이브러리로 Claude API 호출
    """
    import requests
    from app_config import settings
    
    url = "https://gms.ssafy.io/gmsapi/api.anthropic.com/v1/messages"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": settings.GMS_KEY,
        "anthropic-version": "2023-06-01"
    }
    
    payload = {
        "model": "claude-3-5-sonnet-20241022", 
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": message
            }
        ]
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        return {
            "success": True,
            "method": "Requests Library",
            "input": message,
            "response": result["content"][0]["text"],
            "model": result["model"], 
            "usage": result["usage"],
            "status_code": response.status_code
        }
        
    except Exception as e:
        return {
            "success": False,
            "method": "Requests Library",
            "error": str(e),
            "input": message
        }

# JWT 토큰 검증 테스트 엔드포인트
@api_router.get("/auth/verify")
async def verify_token(current_user: dict = Depends(get_current_user)):
    return {
        "message": "Token is valid",
        "user": current_user
    }


# AI 분석 예시 엔드포인트
@api_router.post("/ai/analyze")
async def analyze_data(
    data: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "AI analysis complete",
        "user": current_user["email"],
        "result": f"Analyzed data for user: {current_user['email']}",
        "input_data": data
    }


# WebSocket (no auth)
@api_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        recent_messages = await stream_reader.get_recent_messages(count=5)
        for message in reversed(recent_messages):
            await manager.send_personal_message(json.dumps(message), websocket)
    except Exception as e:
        logger.warning(f"[WebSocket] 최근 메시지 전송 에러: {e}")
    try:
        while True:
            data = await websocket.receive_text()
            logger.info(f"[WebSocket] 클라이언트로부터 수신: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"[WebSocket] 연결 에러: {e}")
        manager.disconnect(websocket)

# WebSocket with JWT auth
@api_router.websocket("/ws/auth")
async def websocket_auth_endpoint(websocket: WebSocket, token: Optional[str] = None):
    if not token:
        await websocket.close(code=4001, reason="Token required")
        return
    if not jwt_validator.validate_token(token):
        await websocket.close(code=4001, reason="Invalid token")
        return
    email = jwt_validator.extract_email(token)
    if not email:
        await websocket.close(code=4001, reason="Invalid token payload")
        return
    await manager.connect(websocket)
    logger.info(f"[WebSocket Auth] User {email} connected")
    try:
        recent_messages = await stream_reader.get_recent_messages(count=5)
        for message in reversed(recent_messages):
            await manager.send_personal_message(json.dumps(message), websocket)
    except Exception as e:
        logger.warning(f"[WebSocket Auth] Error sending recent messages: {e}")
    try:
        while True:
            data = await websocket.receive_text()
            logger.info(f"[WebSocket Auth] Received from {email}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info(f"[WebSocket Auth] User {email} disconnected")
    except Exception as e:
        logger.error(f"[WebSocket Auth] Connection error for {email}: {e}")
        manager.disconnect(websocket)


# ---------- Redis Stream Reader 제어 API ----------
# Redis Stream Reader control
@api_router.post("/stream_reader/start")
async def start_stream():
    if stream_reader.running:
        return {"message": "Stream reader already running"}
    try:
        await stream_reader.start()
        return {"message": "Stream reader started"}
    except Exception as e:
        logger.error(f"Stream reader 시작 실패: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start stream reader: {e}")

@api_router.post("/stream_reader/stop")
async def stop_stream():
    if not stream_reader.running:
        return {"message": "Stream reader already stopped"}
    try:
        await stream_reader.stop()
        return {"message": "Stream reader stopped"}
    except Exception as e:
        logger.error(f"Stream reader 중지 실패: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to stop stream reader: {e}")

@api_router.get("/stream_reader/status")
def stream_status():
    return {"running": stream_reader.running}

# MQTT control
@api_router.post("/mqtt/listener/start")
async def start_mqtt():
    if getattr(mqtt_manager, "is_running", False):
        return {"message": "MQTT listener already running"}
    await mqtt_manager.start()
    return {"message": "MQTT listener started"}

@api_router.post("/mqtt/listener/stop")
async def stop_mqtt():
    if not getattr(mqtt_manager, "is_running", False):
        return {"message": "MQTT listener already stopped"}
    await mqtt_manager.stop()
    return {"message": "MQTT listener stopped"}

@api_router.get("/mqtt/listener/status")
def mqtt_status():
    return {"running": getattr(mqtt_manager, "is_running", False)}

app.include_router(api_router)
app.include_router(realtime_router)
app.include_router(ranking_router)

# ---------- 실행용 진입점 (직접 실행 시) ----------
if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.RELOAD)
