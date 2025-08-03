# main.py

import asyncio
import json
from datetime import datetime
import uvicorn

import aioredis
from paho.mqtt import client as mqtt_client
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from typing import Optional, Dict, Any
from enum import Enum

from app_config import settings

# FastAPI 앱 생성
app = FastAPI(title="FastAPI Server", version="1.0.0")

# CORS 설정 (Spring Boot 서버와 클라이언트 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis 클라이언트
redis = None

async def init_redis():
    global redis
    if redis is None:
        redis = await aioredis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=True
        )

async def publish_to_redis(data: dict):
    await init_redis()
    values = {
        k: json.dumps(v) if isinstance(v, (dict, list)) else str(v)
        for k, v in data.items()
    }
    await redis.xadd(
        settings.REDIS_STREAM_KEY, values, maxlen=10000, approximate=True
    )

# MQTT 콜백 - 브로커 접속 성공 시(rc==0) 지정한 토픽을 구독
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[MQTT] 연결 성공 - {settings.MQTT_BROKER_HOST}: {settings.MQTT_BROKER_PORT}")
        client.subscribe(settings.MQTT_TOPIC)
        print(f"[MQTT] 구독 - {settings.MQTT_TOPIC}")
    else:
        print(f"[MQTT] 연결 실패 - (rc = {rc}")

# 수신 메시지 -> JSON 파싱 -> 타임스탬프 -> 비동기 태스크
def on_message(client, userdata, msg):
    try: 
        payload = msg.payload.decode()
        data = json.loads(payload)
        data["_received_at"] = datetime.utcnow().isoformat()
        asyncio.create_task(publish_to_redis(data))
    except Exception as e:
        print(f"[ERROR] 에러 메시지: {e} ")

# 백그라운드 스레드(executor)로 무한 루프 실행
async def start_mqtt():
    loop = asyncio.get_event_loop()
    def mqtt_loop():
        client = mqtt_client.Client()
        client.on_connect = on_connect
        client.on_message = on_message
        client.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, keepalive=60)
        client.loop_forever()
    loop.run_in_executor(None, mqtt_loop)
    print("[MQTT] Listener 시작")
        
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

# 기본 엔드포인트
@app.get("/")
async def root():
    return {"message": "FastAPI Server is running!", "status": "healthy"}

@app.get("/fastapi/health")
async def health_check():
    return {"status": "healthy", "service": "fastapi"}

# JWT 토큰 검증 테스트 엔드포인트
@app.get("/fastapi/auth/verify")
async def verify_token(current_user: dict = Depends(get_current_user)):
    return {
        "message": "Token is valid",
        "user": current_user
    }

# 사용자 전용 엔드포인트 예시
@app.get("/fastapi/user/profile")
async def get_user_profile(current_user: dict = Depends(get_current_user)):
    return {
        "message": "User profile from FastAPI",
        "email": current_user["email"],
        "role": current_user["role"]
    }

# 관리자 전용 엔드포인트 예시
@app.get("/fastapi/admin/stats")
async def get_admin_stats(admin_user: dict = Depends(get_admin_user)):
    return {
        "message": "Admin stats from FastAPI",
        "admin": admin_user["email"],
        "data": "Sensitive admin statistics"
    }

# AI 분석 예시 엔드포인트
@app.post("/fastapi/ai/analyze")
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

if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.RELOAD)
