#!/usr/bin/env bash
set -euo pipefail

api_url="${REMITIA_API_URL:-http://127.0.0.1:8000}"
curl --fail --silent --show-error -X POST "$api_url/api/v1/demo/reset"

