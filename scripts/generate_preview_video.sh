#!/usr/bin/env bash
# Creates a short preview MP4 (800x400) by panning the existing preview image.
# Requires ffmpeg to be installed.
set -euo pipefail
OUT_DIR="$(dirname "$0")/../assets/videos"
mkdir -p "$OUT_DIR"
IN_IMG="$(dirname "$0")/../assets/images/preview.png"
OUT_MP4="$OUT_DIR/preview.mp4"
if [ ! -f "$IN_IMG" ]; then
  echo "No preview image found at $IN_IMG; please add assets/images/preview.png or provide your own." >&2
  exit 1
fi
# Create a 6-second mp4 with gentle horizontal pan
ffmpeg -y -loop 1 -i "$IN_IMG" -vf "scale=1600:800,zoompan=z='min(1.2,zoom+0.001)':x='if(eq(on,1),0, pzoom)':y=0:fps=25:d=150" -t 6 -c:v libx264 -pix_fmt yuv420p -movflags +faststart "$OUT_MP4"

echo "Generated preview video: $OUT_MP4"