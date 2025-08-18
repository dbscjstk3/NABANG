#!/usr/bin/env bash
set -euo pipefail
BASE="${1:-http://localhost}"
echo "[GET] ${BASE}/api/fastapi/realtime/timeseries/gochi7777?hours=12&bucket_sec=60&fill=prev"
curl -fsSL "${BASE}/api/fastapi/realtime/timeseries/gochi7777?hours=12&bucket_sec=60&fill=prev" | head
echo
echo "[GET] ${BASE}/api/fastapi/realtime/sessions/gochi7777/window?hours=12"
curl -fsSL "${BASE}/api/fastapi/realtime/sessions/gochi7777/window?hours=12" | head
echo
