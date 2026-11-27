#!/usr/bin/env sh
# Install frontend npm dependencies.
# Lives one level below the frontend code, so it works identically on the host
# (frontend/scripts) and in a container where the code is mounted at /app.
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$SCRIPT_DIR/.."

exec npm install
