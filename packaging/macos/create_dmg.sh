#!/usr/bin/env bash
set -euo pipefail

APP_PATH="${1:-dist/unSCAN.app}"
OUT_DMG="${2:-packaging/output/unSCAN-v0.1-macOS.dmg}"

if [ ! -d "$APP_PATH" ]; then
  echo "Error: App bundle not found at $APP_PATH" >&2
  exit 1
fi

mkdir -p "$(dirname "$OUT_DMG")"
rm -f "$OUT_DMG"

STAGING_DIR="$(mktemp -d)"
trap 'rm -rf "$STAGING_DIR"' EXIT

cp -R "$APP_PATH" "$STAGING_DIR/unSCAN.app"
ln -s /Applications "$STAGING_DIR/Applications"

hdiutil create \
  -volname "unSCAN" \
  -srcfolder "$STAGING_DIR" \
  -ov \
  -format UDZO \
  "$OUT_DMG"

ls -lh "$OUT_DMG"
