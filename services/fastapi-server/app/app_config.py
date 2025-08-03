import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # 서버
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv*"PORT", 8000)
    RELOAD: bool = os.getenv("RELOAD", "false").lower() == "true"

    # JWT 설정 (Spring Boot와 동일한 SECRET_KEY 사용)
    SECRET_KEY: str = os.getenv("SECRET_KEY")
    ALGORITHM: str = "HS256"

    # MQTT
    MQTT_BROKER_HOST: str = os.getenv("MQTT_BROKER_HOST", "mosquitto")
    MQTT_BROKER_PORT: int = int(os.getenv("MQTT_BROKER_PORT", 1883))
    MQTT_TOPIC: str = os.getenv("MQTT_TOPIC", "sensors/+/data")

    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/1")
    REDIS_STREAM_KEY: str = "sensor_stream"

    # CORS 허용 도메인 (배포 환경이 다르면 .env에 넣어도 무방)
    ALLOWED_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080"
    ]

settings = Settings()