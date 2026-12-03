#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/environment.sh"
mkdir -p "$TEMP_FILE_DIR" "$TMPDIR" "$HF_HOME" "$XDG_CACHE_HOME"
"$KOKORO_RUNTIME/venv/bin/python" "$KOKORO_RUNTIME/verify_install.py"
cd "$KOKORO_SOURCE"
exec "$KOKORO_RUNTIME/venv/bin/python" -m uvicorn api.src.main:app \
  --host 127.0.0.1 --port 8880 --workers 1
