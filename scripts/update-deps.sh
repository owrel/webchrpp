#!/usr/bin/env sh

set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT_DIR="$SCRIPT_DIR/.."

SEEMLESS_REPO="https://github.com/owrel/seemlesspy"

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

echo "==> Updating chrpypy and seemlesspy (backend)"
cd "$ROOT_DIR/backend"
uv lock --upgrade-package chrpypy --upgrade-package seemlesspy
uv sync

echo "==> Updating seemlessts (frontend)"
git clone --depth 1 "$SEEMLESS_REPO" "$TMP_DIR/seemlesspy"

cd "$ROOT_DIR/frontend"
rm -rf seemlessts
cp -R "$TMP_DIR/seemlesspy/seemlessts" seemlessts

cd seemlessts
npm install
npm run build

echo "==> Done"
