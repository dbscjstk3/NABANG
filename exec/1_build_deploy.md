#!/usr/bin/env bash
# exec/build_deploy.sh
# One-click build & deploy for nginx + frontend(Vue) + FastAPI + Redis + MySQL (+Mosquitto/Mongo)
set -euo pipefail
IFS=$'\n\t'

# -------------------- config & helpers --------------------
ROOT_DIR="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$ROOT_DIR"

ENV_FILE="${ENV_FILE:-.env}"
ENV_EXAMPLE="${ENV_EXAMPLE:-exec/scripts/10-env-example.env}"
COMPOSE="${COMPOSE:-docker compose}"
PROJECT_NAME="${COMPOSE_PROJECT_NAME:-ssafyexec}"

STREAM_KEY_DEFAULT="sensor_raw"
DEVICE_ID_DEFAULT="gochi7777"

COLOR() { printf "\033[%sm%s\033[0m\n" "$1" "$2"; }
log()    { COLOR "1;34" "[INFO] $*"; }
warn()   { COLOR "1;33" "[WARN] $*"; }
err()    { COLOR "1;31" "[FAIL] $*"; }

usage() {
cat <<USAGE
Usage: $(basename "$0") [command] [--options]

Commands (default: up-seed-smoke):
up                Build & start containers
down              Stop containers (keep volumes)
reset             Stop and remove volumes (DANGEROUS)
seed              Seed Redis with realistic minute data (today KST)
smoke             Quick API checks against FastAPI via Nginx
logs [svc]        Tail logs (optionally for one service)
status            Show compose status
help              Show this help

Options:
--env FILE        Path to .env (default: ./.env)
--device ID       Device ID for seed (default: ${DEVICE_ID_DEFAULT})
--stream KEY      Redis stream key (default: ${STREAM_KEY_DEFAULT})
--date YYYY-MM-DD Seed target date in KST (default: today)
--skip-seed       Skip seeding after up
-h, --help        Show help

Examples:
$(basename "$0")                       # up -> seed -> smoke
$(basename "$0") up --env .prod.env    # use specific .env
$(basename "$0") seed --date 2025-08-17 --device gochi7777
USAGE
}

need() { command -v "$1" >/dev/null 2>&1 || { err "'$1' is required"; exit 1; }; }

load_env() {
if [[ ! -f "$ENV_FILE" ]]; then
if [[ -f "$ENV_EXAMPLE" ]]; then
warn "ENV not found: $ENV_FILE  → copying example: $ENV_EXAMPLE"
cp "$ENV_EXAMPLE" "$ENV_FILE"
else
warn "ENV example not found, creating minimal $ENV_FILE"
cat > "$ENV_FILE" <<'EOV'
COMPOSE_PROJECT_NAME=ssafyexec
TZ=Asia/Seoul
# ---- Backend ↔ Redis ----
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=nabangnabi
REDIS_DATABASE=1
REDIS_STREAM_KEY=sensor_raw
# ---- MySQL ----
MYSQL_HOST=mysql
MYSQL_PORT=3306
MYSQL_DB=app
MYSQL_USER=app
MYSQL_PASSWORD=app1234
# ---- Frontend ----
VITE_API_BASE=http://localhost/api/fastapi
# ---- Nginx ----
SERVER_NAME=localhost
EOV
fi
fi
# shellcheck disable=SC2046
set -a && source "$ENV_FILE" && set +a
}

base_url() {
# choose http(s) based on SERVER_NAME
local host="${SERVER_NAME:-localhost}"
if [[ "$host" == "localhost" || "$host" == "127.0.0.1" ]]; then
echo "http://localhost"
else
# assume TLS terminated on nginx in prod
echo "https://$host"
fi
}

wait_container() {
# wait until container exists and (best-effort) running
local svc="$1" tries=60
while ((tries--)); do
local id
id="$($COMPOSE ps -q "$svc" || true)"
[[ -n "$id" ]] || { sleep 1; continue; }
local state
state="$(docker inspect -f '{{.State.Status}}' "$id" 2>/dev/null || true)"
if [[ "$state" == "running" ]]; then return 0; fi
sleep 1
done
return 1
}

# -------------------- commands --------------------
cmd_up() {
need docker; need curl
load_env
log "Using env: $ENV_FILE  (PROJECT=$COMPOSE_PROJECT_NAME)"
log "Pull/build images…"
$COMPOSE pull || true
$COMPOSE up -d --build
log "Waiting for core services…"
wait_container nginx         || warn "nginx not confirmed running yet"
wait_container fastapi-server || warn "fastapi-server not confirmed running yet"
wait_container redis         || warn "redis not confirmed running yet"

local url; url="$(base_url)"
log "Probing FastAPI via Nginx: $url/api/fastapi/docs"
if curl -kfsS "$url/api/fastapi/docs" >/dev/null; then
log "FastAPI reachable ✔"
else
warn "FastAPI probe failed (will continue). Check nginx/fasapi logs if UI fails."
fi
}

cmd_down() {
load_env
$COMPOSE down
log "Stopped containers."
}

cmd_reset() {
load_env
$COMPOSE down -v
log "Stopped containers and removed volumes. (DB/Redis wiped)"
}

cmd_logs() {
local svc="${1:-}"
load_env
if [[ -n "$svc" ]]; then
$COMPOSE logs -f --tail=200 "$svc"
else
$COMPOSE logs -f --tail=100
fi
}

cmd_status() {
load_env
$COMPOSE ps
}

cmd_seed() {
load_env
local stream="${STREAM_KEY:-$REDIS_STREAM_KEY}"
stream="${stream:-$STREAM_KEY_DEFAULT}"
local device="${DEVICE_ID:-$DEVICE_ID_DEFAULT}"
local date="${DATE:-}"
[[ -z "$date" ]] && date="$(TZ=Asia/Seoul date +%F)"

log "Seeding Redis stream='$stream' device='$device' date='$date' …"
docker exec -i fastapi-server python - <<'PY' 2>/dev/null | sed 's/^/[seed] /'
import os, random, redis
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

REDIS_HOST=os.getenv("REDIS_HOST","redis")
REDIS_PORT=int(os.getenv("REDIS_PORT","6379"))
REDIS_PASSWORD=os.getenv("REDIS_PASSWORD","nabangnabi")
REDIS_DB=int(os.getenv("REDIS_DATABASE","1"))
STREAM_KEY=os.getenv("STREAM_KEY","sensor_raw")
DEVICE_ID=os.getenv("DEVICE_ID","gochi7777")
DATE=os.getenv("DATE")

r=redis.Redis(host=REDIS_HOST,port=REDIS_PORT,password=REDIS_PASSWORD,db=REDIS_DB,decode_responses=True)
r.ping()

KST=ZoneInfo("Asia/Seoul")
def study_flag(dt):
h=dt.hour
if 1<=h<5: return None               # 완전 공백(기록 없음)
return (7<=h<12) or (13<=h<18) or (20<=h<23)

day=datetime.fromisoformat(DATE).date()
t=datetime(day.year,day.month,day.day,0,0,tzinfo=KST)
end=t+timedelta(days=1)
pst=0
pipe=r.pipeline()
added=skipped=0

while t<end:
flag=study_flag(t)
if flag is None:
skipped+=1
t+=timedelta(minutes=1); continue
if flag:
pst+=1
conc=round(random.uniform(6.5,9.0),2)    # 공부 구간
else:
conc=round(random.uniform(1.0,4.0),2)    # 비공부 구간(임계 미만)

    payload={
        "device_id":DEVICE_ID,
        "timestamp_kst":t.isoformat(),           # KST ISO8601
        "concentration":str(conc),               # 0~10 스케일
        "pure_study_time":str(pst),
        "sensor":'{"tmp":24.2,"humidity":45,"illuminance":180,"co2":620}'
    }
    pipe.xadd(STREAM_KEY, payload)               # ID 자동 (중복 방지)
    added+=1
    if added%1000==0: pipe.execute()
    t+=timedelta(minutes=1)
if added%1000: pipe.execute()
print(f"OK added={added} skipped_noentry={skipped} stream={STREAM_KEY} device={DEVICE_ID} date={DATE}")
PY
# pass vars to python
# shellcheck disable=SC2086
STREAM_KEY="$stream" DEVICE_ID="$device" DATE="$date" REDIS_DATABASE="${REDIS_DATABASE:-1}" REDIS_PASSWORD="${REDIS_PASSWORD:-}" true
log "Seed finished."
}

cmd_smoke() {
load_env
need curl
local url; url="$(base_url)"
log "Smoke: /realtime/timeseries …"
curl -kfsS "$url/api/fastapi/realtime/timeseries/${DEVICE_ID_DEFAULT}?hours=12&bucket_sec=60&fill=prev" | head -c 240; echo
log "Smoke: /realtime/sessions/window …"
curl -kfsS "$url/api/fastapi/realtime/sessions/${DEVICE_ID_DEFAULT}/window?hours=12" | head -c 240; echo
log "Smoke done."
}

# -------------------- arg parse --------------------
CMD="${1:-}"
ARGS=()
while (($#)); do
case "${1:-}" in
up|down|reset|seed|smoke|logs|status|help) CMD="$1"; shift ;;
--env) ENV_FILE="$2"; shift 2 ;;
--device) DEVICE_ID="$2"; shift 2 ;;
--stream) STREAM_KEY="$2"; shift 2 ;;
--date) DATE="$2"; shift 2 ;;
--skip-seed) SKIP_SEED=1; shift ;;
-h|--help) usage; exit 0 ;;
logs) shift ;; # handled above
*) ARGS+=("$1"); shift ;;
esac
done

# -------------------- main flow --------------------
case "${CMD:-}" in
up)
cmd_up
[[ "${SKIP_SEED:-0}" == "1" ]] || cmd_seed
cmd_smoke
;;
down)   cmd_down ;;
reset)  cmd_reset ;;
seed)   cmd_seed ;;
smoke)  cmd_smoke ;;
logs)   cmd_logs "${ARGS[0]:-}" ;;
status) cmd_status ;;
help|"")
if [[ -z "${CMD:-}" ]]; then
cmd_up
[[ "${SKIP_SEED:-0}" == "1" ]] || cmd_seed
cmd_smoke
else
usage
fi
;;
*) usage; exit 1 ;;
esac
