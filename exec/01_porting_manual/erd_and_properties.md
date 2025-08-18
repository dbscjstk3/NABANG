# ERD 및 주요 프로퍼티 파일 정리

## 1. ERD (Entity Relationship Diagram)

본 프로젝트의 데이터베이스 구조는 아래 ERD를 참조하세요.


![img.png](img.png)

## 2. DB 접속 정보
### MySQL
- **Host**: ${MYSQL_HOST}
- **Port**: ${MYSQL_PORT} (기본값: 3306)
- **Database**: ${MYSQL_DB}
- **User**: ${MYSQL_USER}
- **Password**: ${MYSQL_PASS}

### MongoDB
- **URI**: ${MONGO_URI}  


### Redis
- **Host**: ${REDIS_HOST}
- **Port**: ${REDIS_PORT} (기본값: 6379)
- **Password**: ${REDIS_PASSWORD}

### Mosquitto (MQTT Broker)
- **Host**: ${MQTT_HOST}
- **Port**: ${MQTT_PORT} (기본값: 1883)
- **User**: ${MQTT_USER}
- **Password**: ${MQTT_PASS}

---

## 3. 주요 프로퍼티 파일 목록

### 3.1 Spring Boot (Backend)
- `backend/src/main/resources/application.yml`
```yaml
spring:
  datasource:
    url: jdbc:mysql://${MYSQL_HOST}:${MYSQL_PORT}/${MYSQL_DB}?serverTimezone=Asia/Seoul&useSSL=false
    username: ${MYSQL_USER}
    password: ${MYSQL_PASS}
    driver-class-name: com.mysql.cj.jdbc.Driver

  data:
    mongodb:
      uri: ${MONGO_URI}

  redis:
    host: ${REDIS_HOST}
    port: ${REDIS_PORT}
    password: ${REDIS_PASSWORD}

jwt:
  secret: ${JWT_SECRET}
  expiration: 3600000  # 1 hour

cloud:
  aws:
    s3:
      bucket: ${S3_BUCKET}
      access-key: ${S3_KEY}
      secret-key: ${S3_SECRET}
      region: ${S3_REGION}
```

### 3.2 FastAPI

```
MONGO_URI=mongodb://user:password@mongo:27017/nabang?authSource=admin
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=change_me
MQTT_HOST=mosquitto
MQTT_PORT=1883
MQTT_USER=gochi0001
MQTT_PASS=******
```

### 3.3 Nginx

infrastructure/nginx/nginx.conf
```
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://spring:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api/fastapi {
        proxy_pass http://fastapi:8000;
        proxy_set_header Host $host;
    }
}
```

### 3.4 Mosquitto

infrastructure/mosquitto/config/mosquitto.conf
```
persistence true
persistence_location /mosquitto/data/
log_dest stdout

listener 1883
allow_anonymous false
password_file /mosquitto/config/passwd
acl_file /mosquitto/config/acl


infrastructure/mosquitto/config/acl

user gochi0001
topic readwrite mqtt/+/data
```

4. 정리

ERD는 erd.png로 첨부

모든 주요 계정/프로퍼티는 .env에서 관리

Spring Boot, FastAPI, Nginx, Mosquitto는 환경 변수 기반 설정

DB, 캐시, 브로커 등 인프라 접근 정보는 반드시 최신 .env와 동기화 필요