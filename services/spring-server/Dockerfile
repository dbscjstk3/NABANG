# ============================================
# 1) Build stage: 소스코드 복사 후 fat-jar 생성
# ============================================
FROM gradle:7.5.1-jdk17 AS builder

WORKDIR /home/gradle/project

# 캐시 활용을 위해 Gradle wrapper 및 설정 먼저 복사
COPY gradlew gradlew.bat ./
COPY gradle/ ./gradle/
COPY build.gradle settings.gradle ./

# 실행 권한 부여 (Windows 환경 대비)
RUN chmod +x ./gradlew

# 의존성만 먼저 받아두기 (레이어 캐싱)
RUN ./gradlew --no-daemon dependencies --quiet

# 나머지 소스 복사 및 빌드
COPY src/ ./src
RUN ./gradlew --no-daemon clean bootJar --quiet

# ============================================
# 2) Run stage: slim한 OpenJDK 이미지 사용
# ============================================
FROM openjdk:17-jdk-slim

WORKDIR /app

# 비루트(non-root) 사용자 생성 및 전환 (보안 강화)
RUN groupadd -g 1001 spring && \
    useradd -u 1001 -g spring -s /bin/sh -m spring

# 빌드된 jar 복사 및 권한 변경
COPY --from=builder /home/gradle/project/build/libs/*.jar app.jar
RUN chown spring:spring app.jar

# 컨테이너 실행 시 spring 사용자로 동작
USER spring

# 애플리케이션 포트
EXPOSE 8080

# JVM 최적화 옵션
ENV JAVA_OPTS="-XX:MaxRAMPercentage=75.0 \
    -XX:+UseZGC \
    -XX:+UnlockExperimentalVMOptions \
    -Djava.security.egd=file:/dev/./urandom"

# 컨테이너 기동 시 실행 커맨드
ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar app.jar"]
