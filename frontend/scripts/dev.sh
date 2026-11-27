#!/usr/bin/env sh
# Dev frontend: install deps, then start the Vite dev server.
# Lives one level below the frontend code, so it works identically on the host
# (frontend/scripts) and in a container where the code is mounted at /app.
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$SCRIPT_DIR/.."

"$SCRIPT_DIR/install.sh"
exec npm run dev -- --host 0.0.0.0
