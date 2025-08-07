# Makefile for FE_dev (Vite + Docker + Nginx)

APP_NAME = frontend
IMAGE = frontend
DOCKERFILE = Dockerfile
PORT = 3000
NGINX_PORT = 80

.PHONY: help dev build install docker-build docker-run docker-stop docker-remove clean

help:
	@echo "🌱 FE_dev 메이크 명령"
	@echo "make install         # 의존성 설치 (npm ci)"
	@echo "make dev             # 로컬 개발서버 실행 (vite)"
	@echo "make build           # 프로덕션 빌드 (vite build)"
	@echo "make docker-build    # 도커 이미지 빌드"
	@echo "make docker-run      # 도커 컨테이너 빌드+실행"
	@echo "make docker-stop     # 실행중인 컨테이너 정지"
	@echo "make docker-remove   # 정지된 컨테이너 삭제"
	@echo "make clean           # node_modules, dist, 도커 이미지/컨테이너 삭제 전부"

install:
	npm ci

run:  # 개발서버(vite)
	npm run dev

build:  # 프로덕션 빌드
	npm run build

docker-build:  # 도커 이미지 빌드
	docker build -t $(IMAGE) -f $(DOCKERFILE) .

docker-run: docker-build  # 컨테이너 정지/삭제/실행
	docker stop $(APP_NAME) || true
	docker rm $(APP_NAME) || true
	docker run -d --name $(APP_NAME) -p $(PORT):$(NGINX_PORT) $(IMAGE)

docker-stop:
	docker stop $(APP_NAME) || true

docker-remove:
	docker rm $(APP_NAME) || true

clean: docker-stop docker-remove
	rm -rf node_modules dist
	docker image rm $(IMAGE) || true
