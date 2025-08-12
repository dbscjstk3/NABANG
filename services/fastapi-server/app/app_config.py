import os
from dotenv import load_dotenv
from urllib.parse import quote_plus
from functools import cached_property

load_dotenv()

class Settings:
    # 서버
    HOST: str = os.getenv("FASTAPI_HOST", "0.0.0.0")
    PORT: int = int(os.getenv("FASTAPI_PORT", 8000))
    RELOAD: bool = os.getenv("FASTAPI_RELOAD", "false").lower() == "true"

    # JWT 설정
    SECRET_KEY: str = os.getenv("SECRET_KEY")
    ALGORITHM: str = "HS512"

    # MQTT
    MQTT_USER = os.getenv("MQTT_USER", "")
    MQTT_PASS = os.getenv("MQTT_PASS", "")
    MQTT_BROKER_HOST: str = os.getenv("MQTT_BROKER_HOST", "mosquitto")
    MQTT_BROKER_PORT: int = int(os.getenv("MQTT_BROKER_PORT", 1883))
    MQTT_TOPIC: str = os.getenv("MQTT_TOPIC", "mqtt/+/data")
    MQTT_DECISION_TOPIC: str = os.getenv("MQTT_DECISION_TOPIC", "mqtt/+/decision")
    MQTT_PUB_PREFIX: str = os.getenv("MQTT_PUB_PREFIX", "mqtt")

    # Redis
    REDIS_HOST: str = os.getenv("REDIS_HOST", "redis")
    REDIS_PORT: str = os.getenv("REDIS_PORT", "6379")
    REDIS_DB:   str = os.getenv("REDIS_DB",   "1")

    REDIS_PASSWORD_RAW: str = os.getenv("REDIS_PASSWORD", "")
    REDIS_PASSWORD = quote_plus(REDIS_PASSWORD_RAW) if REDIS_PASSWORD_RAW else ""

    # credentials 부분을 상황에 맞게 추가
    if REDIS_PASSWORD:
        _REDIS_CRED = f":{REDIS_PASSWORD}@"
    else:
        _REDIS_CRED = ""

    REDIS_URL: str = (
        f"redis://{_REDIS_CRED}{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
    )

    REDIS_STREAM_KEY: str = os.getenv("REDIS_STREAM_KEY", "study_minutes")
    STREAM_MAXLEN: int = 10000

    #GMS
    GMS_KEY: str = os.getenv("GMS_KEY")
    CLAUDE_BASE_URL: str = "https://gms.ssafy.io/gmsapi/api.anthropic.com/v1/messages"

    # MongoDB raw credentials
    MONGO_USERNAME_RAW: str = os.getenv("MONGO_USERNAME", "")
    MONGO_PASSWORD_RAW: str = os.getenv("MONGO_PASSWORD", "")
    MONGO_USERNAME = quote_plus(MONGO_USERNAME_RAW) if MONGO_USERNAME_RAW else ""
    MONGO_PASSWORD = quote_plus(MONGO_PASSWORD_RAW) if MONGO_PASSWORD_RAW else ""

    MONGO_DATABASE: str = os.getenv("MONGO_DATABASE", "nabang")
    MONGO_HOST: str     = os.getenv("MONGO_HOST", "mongo")
    MONGO_PORT: str     = os.getenv("MONGO_PORT", "27017")

    # credentials 부분은 username/password 모두 있을 때만 추가
    MONGO_URI: str = os.getenv("MONGO_URI")

    SPRING_BASE_INTERNAL: str = os.getenv("SPRING_BASE_INTERNAL", "http://spring")  # 도커 네트워크 내 접근 URL
    SPRING_CHECK_OWNER_PATH: str = os.getenv("SPRING_CHECK_OWNER_PATH", "/api/spring/internal/device/owner")

    # CORS
    ALLOWED_ORIGINS = [
        "http://localhost:5173",
        "http://localhost:8080",
        "http://i13a101.p.ssafy.io",      # 운영 도메인
        "https://i13a101.p.ssafy.io",
    ]

    @property
    def REDIS_DATABASE(self) -> str:
        return self.REDIS_DB

    @cached_property
    def url(self) -> str:
        if self.REDIS_URL:
            return self.REDIS_URL
        pwd = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else ""
        return f"redis://{pwd}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DATABASE}"

settings = Settings()
