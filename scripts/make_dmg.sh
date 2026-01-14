#!/usr/bin/env bash
# Create a macOS .dmg for a built app bundle or folder.
# Usage: ./scripts/make_dmg.sh /path/to/MyApp.app out/MyApp.dmg
set -euo pipefail
if [ "$#" -lt 2 ]; then
  echo "Usage: $0 <app-or-folder-path> <output-dmg-path>" >&2
  exit 2
fi
APP_PATH="$1"
OUT_DMG="$2"
if [ ! -e "$APP_PATH" ]; then
  echo "App path not found: $APP_PATH" >&2
  exit 1
fi
OUT_DIR=$(dirname "$OUT_DMG")
mkdir -p "$OUT_DIR"
TEMP_DIR=$(mktemp -d)
# Create a temporary sparse image, copy files, then convert to compressed DMG
SPARSE="$TEMP_DIR/tmp.sparseimage"
hdiutil create -srcfolder "$APP_PATH" -volname "Dino Runner" -fs HFS+ -format UDRW -ov "$SPARSE"
# Convert to compressed read-only DMG
hdiutil convert "$SPARSE" -format UDZO -imagekey zlib-level=9 -o "$OUT_DMG"
# Clean
rm -rf "$TEMP_DIR"

echo "Created DMG: $OUT_DMG"