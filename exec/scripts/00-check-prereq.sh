#!/usr/bin/env bash
set -euo pipefail
command -v docker >/dev/null || { echo "docker 필요"; exit 1; }
docker compose version >/dev/null || { echo "docker compose v2 필요"; exit 1; }
echo "[OK] prerequisites"
