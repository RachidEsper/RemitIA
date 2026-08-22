#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
api_root="$repo_root/apps/api"
runtime_dir="$repo_root/runtime"
mkdir -p "$runtime_dir"

export REMITIA_DB_PATH="${REMITIA_DB_PATH:-$runtime_dir/remitia.db}"
export REMITIA_UPLOAD_DIR="${REMITIA_UPLOAD_DIR:-$runtime_dir/uploads}"
export REMITIA_DEMO_MODE="${REMITIA_DEMO_MODE:-true}"
export REMITIA_STRICT_LOCAL_AI="${REMITIA_STRICT_LOCAL_AI:-false}"
export REMITIA_QVAC_PROVIDER="${REMITIA_QVAC_PROVIDER:-fake}"
export REMITIA_HOST="${REMITIA_HOST:-127.0.0.1}"

cd "$api_root"
exec .venv/bin/uvicorn remitia_api.main:app --host "$REMITIA_HOST" --port 8000
