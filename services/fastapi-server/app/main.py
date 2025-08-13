# app/main.py

import asyncio
import json
import logging
from datetime import datetime
import uvicorn
from typing import Optional, Dict, Any, List
from enum import Enum

from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
import jwt

from app_config import settings
from redis_stream_consumer import RedisStreamReader
from websocket_manager import manager
from mqtt_listener_manager import mqtt_manager
from mongo_transfer import mongo_transfer
from aggregator import aggregator
from realtime_api import router as realtime_router
from ranking_api import router as ranking_router
from summary_api import router as summary_router
from routers.focus import router as focus_router
from redis_cache import redis_cache
from ranking_sync import sync_mongo_daily_to_redis
from control_api import router as control_router
from studytime_api import router as studytime_router

from pydantic import BaseModel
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
    max_age=3600,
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


async def _warm_ranking_cache():
    try:
        logger.info("[warmup] start: Mongo→Redis ranking sync")
        await sync_mongo_daily_to_redis(date_str="today", dry_run=False)
        logger.info("[warmup] done")
    except Exception as e:
        logger.exception("[warmup] failed: %s", e)

async def _periodic_sync():
    # 5분마다 동기화 (선택)
    while True:
        try:
            await sync_mongo_daily_to_redis(date_str="today", dry_run=False)
            logger.info("[periodic-sync] refreshed")
        except Exception as e:
            logger.warning("[periodic-sync] failed: %s", e)
        await asyncio.sleep(300)


# ---- Startup / Shutdown ----
@app.on_event("startup")
async def _startup_tasks():
    # Redis 초기화
    await redis_cache.init()
    # Stream Reader 시작
    await stream_reader.start()
    # 선택 모듈들 실행
    if mongo_transfer:
        asyncio.create_task(mongo_transfer.transfer_loop())
    if aggregator:
        asyncio.create_task(aggregator.start())
    if mqtt_manager:
        asyncio.create_task(mqtt_manager.start())

    asyncio.create_task(_warm_ranking_cache())
    asyncio.create_task(_periodic_sync())

    logger.info("✅ Startup tasks launched")


@app.on_event("shutdown")
async def _shutdown_tasks():
    await stream_reader.stop()
    if mqtt_manager and getattr(mqtt_manager, "is_running", False):
        await mqtt_manager.stop()
    logger.info("🛑 Shutdown done")


# ---------- 엔드포인트 ----------
@api_router.get("/health")
def health_check():
    return JSONResponse(content={"status": "ok"})

class MessageRequest(BaseModel):
    message: str


# OpenAI Responses API 테스트 엔드포인트
@api_router.post("/test/openai")
async def test_openai_responses(request: MessageRequest):
    """
    OpenAI Responses API 호출 (새로운 형식)
    """
    import httpx

    if not settings.GMS_KEY:
        return {"success": False, "error": "GMS_KEY not configured"}

    url = "https://gms.ssafy.io/gmsapi/api.openai.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.GMS_KEY}"
    }

    payload = {
        "model": "gpt-4o",
        "max_tokens": 1000,  # 응답 길이 제한
        "messages": [
            {
                "role": "system",
                "content": f"Today is {datetime.now().strftime('%Y-%m-%d')}."
            },
            {
                "role": "user",
                "content": request.message
            }
        ]
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()

            result = response.json()

            # Chat Completions API 응답 구조에 맞게 파싱
            response_text = ""
            if result.get("choices") and len(result["choices"]) > 0:
                choice = result["choices"][0]
                if choice.get("message") and choice["message"].get("content"):
                    response_text = choice["message"]["content"]

            return {
                "success": True,
                "method": "OpenAI Chat Completions API",
                "input": request.message,
                "response": response_text,
                "model": result.get("model", ""),
                "usage": result.get("usage", {}),
                "raw_response": result
            }

    except Exception as e:
        logger.error(f"OpenAI API 호출 에러: {str(e)}")
        return {
            "success": False,
            "method": "OpenAI Chat Completions API",
            "error": str(e),
            "input": request.message,
            "error_type": type(e).__name__
        }


# Claude API 테스트 엔드포인트
@api_router.post("/test/claude")
async def test_claude_api(request: MessageRequest):
    """
    Claude API 호출 (Anthropic Messages API)
    """
    import httpx

    if not settings.GMS_KEY:
        return {"success": False, "error": "GMS_KEY not configured"}

    url = "https://gms.ssafy.io/gmsapi/api.anthropic.com/v1/messages"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": settings.GMS_KEY,
        "anthropic-version": "2023-06-01"
    }

    payload = {
        "model": "claude-3-7-sonnet-latest",
        "max_tokens": 1024,
        "system": f"Today is {datetime.now().strftime('%Y-%m-%d')}.",
        "messages": [
            {
                "role": "user",
                "content": request.message
            }
        ]
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()

            result = response.json()

            # Claude Messages API 응답 구조에 맞게 파싱
            response_text = ""
            if result.get("content") and len(result["content"]) > 0:
                # Claude는 content가 배열 형태로 오며, 각 항목에 text가 있음
                content_item = result["content"][0]
                if content_item.get("text"):
                    response_text = content_item["text"]

            return {
                "success": True,
                "method": "Claude Messages API",
                "input": request.message,
                "response": response_text,
                "model": result.get("model", ""),
                "usage": result.get("usage", {}),
                "raw_response": result
            }

    except Exception as e:
        logger.error(f"Claude API 호출 에러: {str(e)}")
        return {
            "success": False,
            "method": "Claude Messages API",
            "error": str(e),
            "input": request.message,
            "error_type": type(e).__name__
        }


# JWT 토큰 검증 테스트 엔드포인트
@api_router.get("/auth/verify")
async def verify_token(current_user: dict = Depends(get_current_user)):
    return {
        "message": "Token is valid",
        "user": current_user
    }


# WebSocket (no auth)
@api_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        recent_messages = await stream_reader.get_recent_messages(count=5)
        for message in reversed(recent_messages):
            await manager.send_personal_message(json.dumps(message, ensure_ascii=False), websocket)
    except Exception:
        pass
    try:
        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                # 필요하면 pong 응답: await websocket.send_text("pong")
                continue
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"[WebSocket] 연결 에러: {e}")
        manager.disconnect(websocket)


@api_router.websocket("/ws/auth")
async def websocket_auth_endpoint(websocket: WebSocket, token: Optional[str] = None):
    if not token or not jwt_validator.validate_token(token):
        await websocket.close(code=4001, reason="Invalid or missing token")
        return
    email = jwt_validator.extract_email(token) or "unknown"
    await manager.connect(websocket)
    logger.info(f"[WebSocket Auth] {email} connected")
    try:
        recent_messages = await stream_reader.get_recent_messages(count=5)
        for message in reversed(recent_messages):
            await manager.send_personal_message(json.dumps(message, ensure_ascii=False), websocket)
        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                continue
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info(f"[WebSocket Auth] {email} disconnected")
    except Exception as e:
        logger.error(f"[WebSocket Auth] Connection error for {email}: {e}")
        manager.disconnect(websocket)


# ---- Stream Reader control ----
@api_router.post("/stream_reader/start")
async def start_stream():
    if stream_reader.running:
        return {"message": "Stream reader already running"}
    await stream_reader.start()
    return {"message": "Stream reader started"}

@api_router.post("/stream_reader/stop")
async def stop_stream():
    if not stream_reader.running:
        return {"message": "Stream reader already stopped"}
    await stream_reader.stop()
    return {"message": "Stream reader stopped"}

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


api_router.include_router(realtime_router)
api_router.include_router(ranking_router)
api_router.include_router(summary_router)
api_router.include_router(focus_router)
api_router.include_router(control_router)
api_router.include_router(studytime_router)

app.include_router(api_router)

# ---------- 실행용 진입점 (직접 실행 시) ----------
if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.RELOAD)
