from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
import jwt
import os
from typing import Optional, Dict, Any
from enum import Enum
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

app = FastAPI(title="FastAPI Server", version="1.0.0")

# CORS 설정 (Spring Boot 서버와 클라이언트 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080"  # Spring Boot 서버
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# JWT 설정 (Spring Boot와 동일한 SECRET_KEY 사용)
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

security = HTTPBearer()

class Role(Enum):
    USER = "USER"
    ADMIN = "ADMIN"

class JWTValidator:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.algorithm = ALGORITHM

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

jwt_validator = JWTValidator(SECRET_KEY)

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

@app.get("/api/health")
def health_check():
    return JSONResponse(content={"status": "ok"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
