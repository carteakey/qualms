#!/usr/bin/env bash
# VoxelBench smoke test: serve a candidate dir, headless-render it, report errors + pixel diversity.
# Usage: smoke_test.sh <dir-or-url> [out.png]
set -euo pipefail

TARGET="${1:?usage: smoke_test.sh <dir-or-url> [out.png]}"
OUT="${2:-/tmp/voxelbench_smoke.png}"
BIN="${CHROME_HEADLESS:-}"
if [[ -z "$BIN" ]]; then
  BIN=$(ls -d ~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | sort -V | tail -1)
fi
if [[ -z "$BIN" || ! -x "$BIN" ]]; then
  echo "No headless chrome found. Install one:"
  echo "  npx -y playwright install chromium-headless-shell"
  exit 1
fi
PORT=8899
SRV_PID=""

if [[ -d "$TARGET" ]]; then
  python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$TARGET" >/dev/null 2>&1 &
  SRV_PID=$!
  trap 'kill $SRV_PID 2>/dev/null || true' EXIT
  URL="http://127.0.0.1:$PORT/index.html"
  for i in $(seq 1 20); do
    curl -sf -o /dev/null "$URL" && break
    sleep 0.5
  done
else
  URL="$TARGET"
fi

LOG=$(mktemp)
"$BIN" --headless --no-sandbox --disable-gpu --enable-unsafe-swiftshader \
  --enable-logging=stderr --window-size=1024,640 --virtual-time-budget=8000 \
  --screenshot="$OUT" "$URL" 2>"$LOG" || true

ERRORS=$(grep -iE 'uncaught|CONSOLE.*error' "$LOG" | grep -viE 'gpu|dbus|sandbox|vaapi' || true)
if [[ -n "$ERRORS" ]]; then
  echo "CONSOLE ERRORS:"; echo "$ERRORS" | head -10
else
  echo "console: clean"
fi

python3 - "$OUT" <<'EOF'
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
px = list(im.getdata())
uniq = len(set(px))
print(f"render: {im.size[0]}x{im.size[1]}, unique colors: {uniq}")
print("verdict:", "SCENE RENDERED" if uniq > 500 else "LIKELY BLANK/FAILED")
EOF
echo "screenshot: $OUT"