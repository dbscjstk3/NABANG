#!/usr/bin/env bash
set -euo pipefail

: "${STREAM_KEY:=sensor_raw}"
: "${DEVICE_ID:=gochi7777}"
: "${DATE:=$(TZ=Asia/Seoul date +%F)}"
: "${REDIS_HOST:=redis}"
: "${REDIS_PORT:=6379}"
: "${REDIS_PASSWORD:=nabangnabi}"
: "${REDIS_DB:=1}"

docker exec -i fastapi-server python - <<'PY'
import os, random, redis
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

REDIS_HOST=os.getenv("REDIS_HOST","redis")
REDIS_PORT=int(os.getenv("REDIS_PORT","6379"))
REDIS_PASSWORD=os.getenv("REDIS_PASSWORD","nabangnabi")
REDIS_DB=int(os.getenv("REDIS_DB","1"))
STREAM_KEY=os.getenv("STREAM_KEY","sensor_raw")
DEVICE_ID=os.getenv("DEVICE_ID","gochi7777")
DATE=os.getenv("DATE")

r=redis.Redis(host=REDIS_HOST,port=REDIS_PORT,password=REDIS_PASSWORD,db=REDIS_DB,decode_responses=True)
r.ping()

KST=ZoneInfo("Asia/Seoul")
def study_flag(dt):
    h=dt.hour
    if 1<=h<5: return None      # 완전 공백 구간(기록 자체 없음)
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
        t+=timedelta(minutes=1)
        continue
    if flag:
        pst+=1
        conc=round(random.uniform(6.5,9.0),2)
    else:
        conc=round(random.uniform(1.0,4.0),2)

    payload={
        "device_id":DEVICE_ID,
        "timestamp_kst":t.isoformat(),
        "concentration":str(conc),
        "pure_study_time":str(pst),
        "sensor":'{"tmp":24.2,"humidity":45,"illuminance":180,"co2":620}'
    }
    pipe.xadd(STREAM_KEY, payload)  # ID 자동 (중복/과거 ID 오류 방지)
    added+=1
    if added%1000==0: pipe.execute()
    t+=timedelta(minutes=1)
if added%1000: pipe.execute()
print(f"[OK] seed: added={added}, skipped={skipped}, stream={STREAM_KEY}, device={DEVICE_ID}, date={DATE}")
PY
