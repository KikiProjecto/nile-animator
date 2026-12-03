# Nile local Kokoro runtime

Isolated CPU installation of `remsky/Kokoro-FastAPI` release **v0.10.0**, source
commit `f2a5270d2ccd9590bc87e2393c774814f23fe7a1`. The upstream checkout is
`../kokoro-fastapi`; do not edit it for project customizations. This folder owns
the Python environment, weights, caches, temporary files and local clients.

## Start, check and stop

Run from Nile's workspace:

```bash
python3 tools/kokoro-runtime/service.py start
python3 tools/kokoro-runtime/service.py status
python3 tools/kokoro-runtime/service.py stop
```

`start` launches a detached, manually managed process, not a boot service. It
returns `starting`; wait for `status` to report `healthy: true` before generating.
The service listens only on `127.0.0.1:8880`. Logs are `server.log`; exact PID and
process-start identity are in `service.json`. Stop acts only on the process group
with that matching identity. `status` is read-only. A stopped service retains
models and caches on disk.

The web player is available at `http://127.0.0.1:8880/web/` on this OpenBot host
while running. The UI itself was not visually tested. No login or paid API is
required by this local setup. CORS, debug endpoints, websockets, tuning and local
voice saving are disabled in the launch environment. Local API callers need no
authentication; do not expose the port to a network.

## Generate a take

```bash
python3 tools/kokoro-runtime/speech.py \
  --input-file path/to/approved-line.txt \
  --voice af_heart --captions \
  --output path/to/new-take.wav
```

For a custom blend:

```bash
python3 tools/kokoro-runtime/speech.py \
  --text 'Try the pump, gently.' \
  --voice 'af_bella(2)+af_sky(1)' --captions \
  --output path/to/new-blended-take.wav
```

Use the returned `/v1/audio/voices` inventory rather than guessing names. Setup
proof includes a saved inventory of 72 upstream stock/legacy/shipped voice packs.
Only `af_heart`, `am_fenrir` and the above blend were technically auditioned here.
Do not interpret every listed voice or language as production-approved.

The client accepts exactly one of `--text` and `--input-file`, plus `--voice`,
`--speed` (0.5–2.0; default 1.0), required `--output`, and optional `--captions`.
It calls only the fixed loopback URL and refuses an existing WAV or matching JSON
filename. Each call writes:

- WAV audio from `/v1/audio/speech`, or `/dev/captioned_speech` with `--captions`.
- Matching JSON containing the exact input, voice expression, speed, measured
  HTTP generation time, `timestamps`, `raw_timestamps` and review limitations.

Caption events are model-derived, not a separate speech-recognition audit.
`timestamps` excludes punctuation-only events; `raw_timestamps` preserves them.
The setup found final-period events ending 54–74 ms beyond the actual audio.
Do not stretch the picture or audio to match those punctuation events. For every
production take, measure the WAV duration and require spoken-token times within
its bounds, then group captions by meaning and review pronunciation/semantic
coverage. WAV streaming headers can have sentinel lengths; read duration with
`ffprobe` or SoundFile, not Python's `wave` header frame count.

## Keep generation efficient

Keep one service running during a recording session so the model and G2P pipeline
stay loaded. `MODEL_AUTO_UNLOAD_TIMEOUT_SECONDS` remains the upstream zero
default, so the model stays resident until stopped. The launch wrapper limits
OpenMP/MKL to four threads for this Intel CPU; this is a local baseline, not an
optimized benchmark. Generate approved dialogue in bounded lines, keep take
files, reuse unchanged takes, and reuse word timing with the exact corresponding
audio. Do not change a voice, text or speed while reusing old timing.

The API caches per-language pipelines and recently used voice tensors. That
does not make generation instantaneous and does not cache completed narration
for Nile. Actual first/repeat timings and all retained test audio hashes are in
`../../.openbot-memory/kokoro-setup-20261202/verification.json`. Do not promise a
speed increase from cache reuse without measuring the relevant request.

## Reference tuning boundary

This pinned release includes the experimental `/dev/tune` mechanism, but
`ENABLE_INNO_TUNER=false` and `ALLOW_LOCAL_VOICE_SAVING=false`. Its disabled 403
response was verified. Tuner weights were not downloaded, and no human reference
recording was used. Upstream describes it as tuning toward a reference, not
exact voice cloning. It is English-only according to the pinned source docs.
Any future reference test needs a recording the user owns or has permission to
use, a separate model/terms review, explicit activation and a checked audition.
No exact-clone capability is claimed by this installation.

## Reproduce and verify

The installed environment uses an existing uv-managed Python 3.12.8 and the
unmodified upstream `uv.lock`, with the `cpu` extra. No Docker daemon was running;
no Docker or system configuration was changed. The environment contains
`torch 2.8.0+cpu`, without CUDA runtime downloads.

```bash
UV_PROJECT_ENVIRONMENT="$PWD/tools/kokoro-runtime/venv" \
UV_CACHE_DIR="$PWD/tools/kokoro-runtime/uv-cache" \
uv sync --project tools/kokoro-fastapi --frozen --extra cpu \
  --no-dev --no-install-project \
  --python /home/kiki/.local/share/uv/python/cpython-3.12.8-linux-x86_64-gnu/bin/python3.12
python3 tools/kokoro-runtime/prepare_model.py
python3 tools/kokoro-runtime/verify_install.py
tools/kokoro-runtime/venv/bin/python tools/kokoro-runtime/verify_runtime.py
```

The last command checks retained setup auditions and the running service; it
does not request new speech. Setup samples are private test proof, not finished
film deliverables. The base-model downloader calls only the reviewed base-model
function, avoiding the upstream command's automatic tuner download. It verifies
the source-pinned SHA-256 values before accepting the model. Every launch verifies
source revision/tracked-file integrity and both base-model hashes again.

Kokoro v1.0 is pinned to model revision
`41e5892b9d8b43e56fc560f892312a328a410973`. Expected weights SHA-256:
`496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4`.
Expected config SHA-256:
`5abb01e2403b072bf03d04fde160443e209d7a0dad49a423be15196b9b43c17f`.

Upstream wrapper licence: Apache-2.0 (`../kokoro-fastapi/LICENSE`). The pinned
model card declares Apache-2.0; its retained copy and installed dependency licence
metadata are in the setup evidence folder. Third-party package terms remain
applicable. No upstream scripts were allowed to install system software, update
the checkout, fetch optional tuner weights or publish anything.

Technical smoke checks are separate from human listening, acting quality,
pronunciation, multilingual coverage and long production runs, which remain
unchecked. Nile's production workflow still owns audition selection, full
soundtrack mixing, loudness/true peak, semantic captions and final-MP4 checks.
