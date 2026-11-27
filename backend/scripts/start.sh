#!/usr/bin/env sh
# Production backend: FastAPI without auto-reload.
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$SCRIPT_DIR/.."

UVICORN=uvicorn

# Bind to loopback by default. Set HOST=0.0.0.0 when running inside a container.
exec "$UVICORN" app.main:app --host "${HOST:-127.0.0.1}" --port "${PORT:-8000}"
