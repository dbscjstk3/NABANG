# 포팅 매뉴얼 (Porting Manual)

## 0. 개요
본 문서는 GitLab 소스를 클론한 이후 동일한 환경에서 프로젝트를 **빌드(Build)**하고 **배포(Deploy)**할 수 있도록 가이드를 제공합니다.  
대상 시스템은 다음과 같은 주요 컴포넌트로 구성되어 있습니다:

- **Frontend**: Vue 3 (Vite 기반)
- **Backend**: Spring Boot (Java 17)
- **Realtime API**: FastAPI (Python 3.11)
- **Infra**: MySQL, MongoDB, Redis, Mosquitto, Nginx, Docker Compose

---

## 1. 사양 및 버전
| 항목 | 버전 / 제품 |
|------|-------------|
| OS | Ubuntu 22.04 LTS |
| JDK | Temurin OpenJDK 17 |
| Node.js | 20.x (권장) |
| 패키지 매니저 | pnpm 9.x (또는 npm) |
| Python | 3.11 |
| Docker | 24.x 이상 |
| Docker Compose | v2 이상 |
| MySQL | 8.0.x |
| MongoDB | 6.x |
| Redis | 7.x |
| Mosquitto | 2.x |
| Nginx | 1.24 이상 |
| IDE (선택) | IntelliJ IDEA 2024.1+, VSCode 1.9x+ |

---

## 2. 환경 변수 정의
실행 전 반드시 `.env` 파일을 작성해야 합니다. 기본 템플릿은 `exec/05_env_and_scripts/.env.example`을 참고하세요.

| Key | 설명 | 예시 |
|-----|------|------|
| MYSQL_HOST / PORT | MySQL 주소 | mysql / 3306 |
| MYSQL_USER / PASS | MySQL 계정 | root / **** |
| MYSQL_DB | 데이터베이스명 | nabang |
| MONGO_URI | MongoDB 연결 URI | mongodb://user:pass@mongo:27017/nabang?authSource=admin |
| REDIS_HOST / PORT / PASSWORD | Redis 연결 정보 | redis / 6379 / ****** |
| FASTAPI_BASE_URL | FastAPI API 엔드포인트 | http://fastapi:8000 |
| SPRING_PROFILES_ACTIVE | Spring Boot 프로필 | prod |
| JWT_SECRET | JWT 서명 키 | 랜덤 문자열 |
| OAUTH_GOOGLE_ID/SECRET | Google OAuth2.0 | 콘솔에서 발급 |
| OAUTH_NAVER_ID/SECRET | Naver OAuth2.0 | 콘솔에서 발급 |
| OAUTH_KAKAO_ID/SECRET | Kakao OAuth2.0 | 콘솔에서 발급 |
| S3_BUCKET / S3_KEY / S3_SECRET / S3_REGION | AWS S3 업로드용 | my-bucket / … |
| MQTT_HOST / PORT / USER / PASS | Mosquitto MQTT | mosquitto / 1883 / gochi0001 / ****** |

---

## 3. GitLab 소스 클론
```bash
git clone https://lab.ssafy.com/s13-webmobile3-sub1/S13P11A101.git
cd S13P11A101
```

## 4. 빌드 가이드
### 4.1 Frontend (Vue 3)
```
cd frontend
npm run build   
```

결과물: frontend/dist/

### 4.2 Backend (Spring Boot)
cd backend
./gradlew clean bootJar


결과물: backend/build/libs/backend-*.jar

### 4.3 FastAPI
cd fastapi
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

## 5. 배포(Deployment)
### 5.1 도커 컴포즈 준비

exec/05_env_and_scripts/docker-compose.example.yml → 루트에 docker-compose.yml로 복사

.env.example → .env로 복사 후 값 입력

### 5.2 실행
docker compose pull
docker compose up -d --build
docker compose ps

### 5.3 컨테이너 확인
docker ps

## 6. 배포 시 특이사항 및 트러블슈팅

80 포트 충돌

sudo ss -tuln | grep :80


→ 기존 프로세스 종료하거나 docker-compose.yml에서 Nginx 포트 수정

MySQL/Mongo 인증 실패

.env 계정/비밀번호 확인

초기 컨테이너 로그 확인: docker logs mysql

Mosquitto ACL 오류

mosquitto.conf에서 acl_file 경로 확인

MQTT_USER, MQTT_PASS와 passwd 파일 동기화 필요

타임존 문제

DB/컨테이너 TZ=Asia/Seoul 권장

## 7. DB 접속 정보 및 ERD/프로퍼티 파일 목록

ERD: exec/01_porting_manual/erd.png 참조

application.yml (Spring Boot): 주요 DB, Redis, 외부 API 설정 포함

nginx.conf: 프록시 설정 및 SSL 적용

mosquitto.conf: MQTT 브로커 계정 및 ACL 정의

## 8. 로그 및 모니터링
# 컨테이너 로그 확인
docker logs -f spring-server


## 9. 백업 및 복원

DB 덤프 및 복원 방법은 exec/03_db_dump 폴더 내 문서를 참고하세요.

MySQL: RESTORE_MYSQL.md

MongoDB: RESTORE_MONGO.md

## 10. 참고

프로젝트별 세부 환경 변수/외부 서비스 정보는 exec/02_external_services/EXTERNAL_SERVICES.md 참조

시연 및 테스트 시나리오는 exec/04_test_scenarios/DEMO_SCENARIOS.md 참조