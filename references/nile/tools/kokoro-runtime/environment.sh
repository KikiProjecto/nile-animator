#!/usr/bin/env bash
# Sourced only by the local launch wrapper. No account or boot configuration.
KOKORO_RUNTIME="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
KOKORO_SOURCE="$(dirname -- "$KOKORO_RUNTIME")/kokoro-fastapi"
export USE_GPU=false DEVICE_TYPE=cpu HOST=127.0.0.1 PORT=8880
export MODEL_DIR="$KOKORO_RUNTIME/models"
export VOICES_DIR="$KOKORO_SOURCE/api/src/voices/v1_0"
export WEB_PLAYER_PATH="$KOKORO_SOURCE/web"
export TEMP_FILE_DIR="$KOKORO_RUNTIME/temp_audio"
export TMPDIR="$KOKORO_RUNTIME/tmp"
export HF_HOME="$KOKORO_RUNTIME/huggingface"
export XDG_CACHE_HOME="$KOKORO_RUNTIME/cache"
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 DO_NOT_TRACK=1
export ENABLE_INNO_TUNER=false ALLOW_LOCAL_VOICE_SAVING=false
export ENABLE_DEBUG_ENDPOINTS=false ALLOW_DEV_UNLOAD=false
export ENABLE_WEBSOCKET_TTS=false CORS_ENABLED=false
export API_LOG_LEVEL=INFO OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
export PYTHONPATH="$KOKORO_SOURCE:$KOKORO_SOURCE/api"
export PATH="$KOKORO_RUNTIME/venv/bin:$PATH"
