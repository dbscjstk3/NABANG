2. 프로젝트에서 사용하는 외부 서비스 정보
   2-1. 이메일 발송 (JavaMail + SMTP)

용도: 회원가입 인증, 비밀번호 재설정, 공지 메일 발송

프로토콜: SMTP (TLS/SSL)

권장 계정 정책: 전용 발송 계정 사용, 2FA + 앱 비밀번호(또는 발송 전용 비밀키) 사용, 발송 도메인에 SPF/DKIM/DMARC 설정

환경변수(.env)
```
MAIL_FROM_NAME=StudyMate
MAIL_FROM_ADDRESS=no-reply@your-domain.com

MAIL_HOST=smtp.gmail.com       # 예: Gmail
MAIL_PORT=587                  # TLS(STARTTLS). SSL이면 465
MAIL_USERNAME=your-id@gmail.com
MAIL_PASSWORD=app-password-or-token
MAIL_USE_TLS=true
MAIL_USE_SSL=false
MAIL_CONNECTION_TIMEOUT_MS=10000
MAIL_WRITE_TIMEOUT_MS=10000
MAIL_READ_TIMEOUT_MS=10000
```
Java(Spring) 설정 예
```
@Bean
JavaMailSender mailSender(
@Value("${MAIL_HOST}") String host,
@Value("${MAIL_PORT}") int port,
@Value("${MAIL_USERNAME}") String user,
@Value("${MAIL_PASSWORD}") String pass,
@Value("${MAIL_USE_TLS}") boolean useTls,
@Value("${MAIL_USE_SSL}") boolean useSsl
){
JavaMailSenderImpl s = new JavaMailSenderImpl();
s.setHost(host);
s.setPort(port);
s.setUsername(user);
s.setPassword(pass);
Properties p = s.getJavaMailProperties();
p.put("mail.transport.protocol","smtp");
p.put("mail.smtp.auth","true");
p.put("mail.smtp.starttls.enable", String.valueOf(useTls));
p.put("mail.smtp.ssl.enable",     String.valueOf(useSsl));
p.put("mail.debug","false");
return s;
}
```
테스트

Jenkins에서 “스모크 메일” 스텝으로 제목 Smoke Test 메일을 발송해 성공/실패 로그를 확인.

실패 시 흔한 원인: 포트/암호화 불일치, 앱 비밀번호 미설정, 발신자 도메인 SPF/DKIM 미설정.

Gmail을 쓰는 경우: 계정에 2단계 인증 → 앱 비밀번호 생성 → MAIL_PASSWORD에 설정.

2-2. GMS API

GMS가 팀 문서에서 Google Mobile/Maps/FCM 중 무엇을 의미하는지에 따라 아래 중 해당되는 블록만 남겨주세요.

(A) Google Maps API(지오코딩/지도/거리계산) 사용 시

콘솔: Google Cloud Console → APIs & Services → Credentials

필요 권한: Maps JavaScript API, Geocoding API, Distance Matrix API (사용한 기능만 활성화)

보안: API Key를 프런트에 노출 시 도메인 제한(HTTP referrer), 백엔드 호출이면 IP 제한 권장

.env

GOOGLE_MAPS_API_KEY=AIzaSy...      # 서버 사이드에서만 쓰면 노출 금지


백엔드 호출 예

# (예시) 서버에서 Geocoding 호출 시
# requests.get("https://maps.googleapis.com/maps/api/geocode/json",
#   params={"address": addr, "key": os.getenv("GOOGLE_MAPS_API_KEY")})

(B) Firebase Cloud Messaging(FCM) 사용 시

콘솔: Firebase Console → 프로젝트 설정 → 서비스 계정 → 비공개 키(JSON)

백엔드는 서비스 계정 JSON을 사용, 프런트는 FCM Web SDK로 토큰 취득

.env

FIREBASE_PROJECT_ID=your-proj
FIREBASE_CLIENT_EMAIL=fcm-admin@your-proj.iam.gserviceaccount.com
FIREBASE_PRIVATE_KEY=-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n

2-3. Jenkins (CI/CD)

용도: 빌드·테스트·도커 이미지 빌드·배포(docker compose)

트리거: GitLab Webhook (push/merge)

크리덴셜 보관: Jenkins Credentials에 보관하고 파이프라인에서 참조

smtp-user/smtp-pass (Username with password)

dockerhub-cred (DockerHub, 필요 시)

ssh-key (배포 서버 접근이 필요할 때)

gcp-api-key 또는 fcm-service-json (GMS 관련)

예시 Jenkinsfile 요약
```
pipeline {
agent any
environment {
COMPOSE_PROJECT_NAME = 'ssafyexec'
MAIL_HOST = credentials('smtp-host')      // 필요 시
MAIL_USERNAME = credentials('smtp-user')
MAIL_PASSWORD = credentials('smtp-pass')
GOOGLE_MAPS_API_KEY = credentials('gcp-api-key')
}
stages {
stage('Checkout'){ steps { checkout scm } }
stage('Build'){ steps { sh 'docker compose -f docker-compose.yml build' } }
stage('Unit Test'){ steps { sh './gradlew test' } }
stage('Deploy'){
steps {
sh '''
set -e
# env 파일 생성/갱신 (민감정보는 Jenkins Credentials에서 주입)
cat > .env <<EOF
COMPOSE_PROJECT_NAME=${COMPOSE_PROJECT_NAME}
REDIS_HOST=redis
REDIS_PASSWORD=${REDIS_PASSWORD}
REDIS_DATABASE=1
REDIS_STREAM_KEY=sensor_raw
MAIL_HOST=${MAIL_HOST}
MAIL_USERNAME=${MAIL_USERNAME}
MAIL_PASSWORD=${MAIL_PASSWORD}
GOOGLE_MAPS_API_KEY=${GOOGLE_MAPS_API_KEY}
SERVER_NAME=${SERVER_NAME}
EOF
docker compose up -d
'''
}
}
stage('Smoke'){
steps {
sh '''
curl -fsS http://localhost/api/fastapi/realtime/timeseries/gochi7777?hours=12&bucket_sec=60&fill=prev | head -c 160
'''
}
}
}
post {
always { archiveArtifacts artifacts: '**/build/reports/tests/**', allowEmptyArchive: true }
failure { mail to: 'dev@your-domain.com', subject: "Jenkins 실패", body: "파이프라인 실패" }
}
}
```

운영 서버에 별도 Jenkins 에이전트가 없으면:

빌드는 Jenkins에서, 2) 배포는 SSH로 원격 서버에서 docker compose pull/up -d 실행.

2-4. 그 외(미사용 시 표시)

소셜 로그인: 미사용

SMS/문자 게이트웨이: 미사용

포톤/실시간 게임/메시징 등: 미사용

Let’s Encrypt(SSL): Nginx + certbot 사용 시 도메인/포트(80/443) 개방 필요. 자동 갱신 cron 설명은 배포 문서 참조.