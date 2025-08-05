# app/app_config.py

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # 서버
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))
    RELOAD: bool = os.getenv("RELOAD", "false").lower() == "true"

    # JWT 설정 (Spring Boot와 동일한 SECRET_KEY 사용)
    SECRET_KEY: str = os.getenv("SECRET_KEY")
    ALGORITHM: str = "HS512"

    # MQTT
    MQTT_BROKER_HOST: str = os.getenv("MQTT_BROKER_HOST", "mosquitto")
    MQTT_BROKER_PORT: int = int(os.getenv("MQTT_BROKER_PORT", 1883))
    MQTT_TOPIC: str = os.getenv("MQTT_TOPIC", "sensors/+/data")

    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/1")
    REDIS_STREAM_KEY: str = "sensor_stream"

    #GMS
    GMS_KEY: str = os.getenv("GMS_KEY")
    CLAUDE_BASE_URL: str = "https://gms.ssafy.io/gmsapi/api.anthropic.com/v1/messages"
    
    # MongoDB
    MONGO_USERNAME: str = os.getenv("MONGO_USERNAME")
    MONGO_PASSWORD: str = os.getenv("MONGO_PASSWORD")
    MONGO_DATABASE: str = os.getenv("MONGO_DATABASE", "nabang")
    MONGO_HOST: str = os.getenv("MONGO_HOST", "mongodb")
    MONGO_PORT: str = os.getenv("MONGO_PORT", "27017")

    MONGODB_URI: str = (
        f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}"
        f"@{MONGO_HOST}:{MONGO_PORT}/{MONGO_DATABASE}?authSource=admin"
    )

    # CORS 허용 도메인 (배포 환경이 다르면 .env에 넣어도 무방)
    ALLOWED_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080"
    ]

settings = Settings()