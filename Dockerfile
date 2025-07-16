# 1) Build stage: 소스코드 복사 후 fat‑jar 생성
FROM gradle:7.5.1-jdk17 AS builder

WORKDIR /home/gradle/project

# 캐시 활용을 위해 gradle wrapper 및 설정 먼저 복사
COPY gradlew gradlew.bat ./
COPY gradle/ ./gradle/
COPY build.gradle settings.gradle ./

# 실행 권한 부여 (Windows 환경 대비)
RUN chmod +x ./gradlew

# 의존성만 먼저 받아두기
RUN ./gradlew --no-daemon dependencies

# 나머지 소스 복사 & 빌드
COPY src ./src
RUN ./gradlew --no-daemon clean bootJar

# 2) Run stage: slim한 OpenJDK 이미지 사용
FROM openjdk:17-jdk-slim

WORKDIR /app

# builder 에서 만든 jar 복사
COPY --from=builder /home/gradle/project/build/libs/*.jar app.jar

# 앱 포트
EXPOSE 8080

# 컨테이너 기동 시 실행 커맨드
ENTRYPOINT ["java", "-jar", "app.jar"]
