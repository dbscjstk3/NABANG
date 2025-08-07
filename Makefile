# Makefile for nabang Spring Boot project (Docker-focused)
.PHONY: help run test clean cache docker-up docker-down docker-logs restart re superclean

COMPOSE_FILE := docker-compose.yml

help:
	@echo "Available targets:"
	@echo "  make run           Run the application in Docker"
	@echo "  make docker-up     Start all services with Docker Compose (background)"
	@echo "  make docker-down   Stop all Docker services"
	@echo "  make docker-logs   Show Docker logs"
	@echo "  make restart       Quick restart: down → rebuild → up"
	@echo "  make re            Complete restart: down → clean Docker → rebuild → up"
	@echo "  make test          Run tests in Docker"
	@echo "  make clean         Clean build artifacts"
	@echo "  make cache         Remove Gradle cache (optional)"

# Docker에서 실행 (기본)
run:
	@echo "Starting application in Docker..."
	docker-compose up --build -d

# Docker 서비스 시작 (백그라운드)
docker-up:
	@echo "Starting all services with Docker Compose..."
	docker-compose up --build -d

# Docker 서비스 중지
docker-down:
	@echo "Stopping all Docker services..."
	docker-compose down -v

# Docker 로그 확인
docker-logs:
	docker-compose logs -f

# 빠른 재시작 (이미지 유지)
restart:
	@echo "Quick restart process starting..."
	@echo "1. Stopping Docker containers..."
	docker-compose down
	@echo "2. Rebuilding and starting..."
	docker-compose up --build -d
	@echo "Quick restart finished!"

# 완전 재시작: Docker 완전 정리 → 다시 빌드 및 실행 (캐시 정리 제외)
re:
	@echo "Complete restart process starting..."
	@echo "1. Stopping and removing all Docker containers and volumes..."
	docker-compose down -v
	@echo "2. Removing Docker images..."
	docker-compose down --rmi all
	@echo "3. Rebuilding and starting all services..."
	docker-compose up --build -d
	@echo "Complete restart finished!"

# Docker에서 테스트 실행
test:
	@echo "Running tests in Docker..."
	docker-compose run --rm app ./gradlew test

# 빌드 결과물 정리
clean:
	@echo "Cleaning build artifacts..."
	docker-compose run --rm app ./gradlew clean

# Gradle 캐시 삭제 (선택적 사용)
cache:
	@echo "Removing Gradle cache..."
	@echo "Warning: This may fail if files are in use by IDE or Gradle daemon"
	-@if [ -d "$$HOME/.gradle/caches" ]; then rm -rf "$$HOME/.gradle/caches"; fi
	-@if [ -d "$$USERPROFILE/.gradle/caches" ]; then rm -rf "$$USERPROFILE/.gradle/caches"; fi

PHONY: mac
mac: ## Mac에서 완전 재시작 (make re 역할)
ifeq ($(shell uname -s),Darwin)
	@echo "🍎 Mac 환경에서 완전 재시작 중..."
	docker compose -f $(COMPOSE_FILE) down -v
	docker compose -f $(COMPOSE_FILE) build --no-cache
	docker compose -f $(COMPOSE_FILE) up -d
	@echo "✅ Mac 재시작 완료!"
else
	@echo "❌ 이 명령어는 Mac에서만 사용 가능합니다."
	@echo "Windows에서는 'make rebuild'를 사용하세요."
endif

.PHONY: macrun
macrun: ## Mac에서 캐시 유지하며 모든 서비스 재빌드 및 실행
ifeq ($(shell uname -s),Darwin)
	@echo "🍎 Mac 환경에서 캐시 유지하며 전체 서비스 재실행 중..."
	docker compose -f $(COMPOSE_FILE) up -d --build
	@echo "✅ Mac run 완료: 모든 서비스가 재시작되었습니다."
else
	@echo "❌ 'make macrun'은 Mac에서만 사용할 수 있습니다."
	@echo "Windows에서는 'make rebuild'를 사용하세요."
endif

