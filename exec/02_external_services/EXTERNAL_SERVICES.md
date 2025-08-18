# 외부 서비스 계정 및 설정 정리

본 문서는 프로젝트에서 활용된 외부 서비스(인증/클라우드/빌드 자동화 등)의 계정 및 설정 정보를 정리합니다.  
⚠️ 실제 비밀번호, 키 값 등 민감 정보는 `.env` 파일이나 안전한 채널을 통해 별도로 공유됩니다.

---

## 1. Jenkins
- **사용 목적**: CI/CD 파이프라인 (자동 빌드 & 배포)
- **접속 URL**: http://{JENKINS_SERVER}:8080
- **계정/역할**:
    - 관리자(Admin): 빌드 Job 생성 및 파이프라인 관리
    - 일반 사용자(User): Job 실행/결과 확인
- **필요 정보**:
    - Jenkins 서버 주소
    - GitLab Access Token (레포지토리 접근용)
    - Docker Hub / EC2 접속 정보
- **비고**:
    - 주요 Job: `build-frontend`, `build-backend`, `deploy-ec2`
    - Webhook: GitLab → Jenkins 트리거

---

## 2. GMS API (Google Mobile Services API, 예: Firebase Cloud Messaging 등)
- **사용 목적**: 푸시 알림 전송 (앱 사용자 알림 서비스)
- **콘솔 URL**: https://console.firebase.google.com/
- **계정/역할**: 프로젝트 Owner 계정에서 API Key 발급
- **필요 정보**:
    - Server Key (FCM API Key)
    - Sender ID (프로젝트 번호)
    - App 등록 SHA-1 키
- **비고**:
    - API 호출 시 Bearer Token 또는 Legacy Server Key 필요
    - `.env` 내 `GMS_API_KEY`로 관리

---

## 3. AWS EC2
- **사용 목적**: 서비스 배포 서버 (Docker, Nginx, Backend, FastAPI, DB 등 실행)
- **콘솔 URL**: https://console.aws.amazon.com/ec2/
- **계정/역할**: AWS IAM User (EC2 접근 가능 권한)
- **필요 정보**:
    - EC2 인스턴스 ID
    - Public IP / Domain
    - SSH Key (pem 파일)
- **비고**:
    - 보안 그룹(Security Group): 22(SSH), 80(HTTP), 443(HTTPS), 3306(MySQL), 6379(Redis) 등 열림
    - 배포는 Jenkins Job 또는 수동 `docker compose up -d`

---

## 4. 정리
- **Jenkins**: CI/CD 자동화
- **GMS API**: 푸시 알림 처리
- **AWS EC2**: 서비스 운영 서버

모든 민감 정보(API Key, Secret, Access Key 등)는 `.env` 또는 안전한 채널을 통해 별도로 공유해야 하며, Git 저장소에는 포함되지 않습니다.
