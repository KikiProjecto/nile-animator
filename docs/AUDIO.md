# Narration, captions and complete sound

Read the [captured voice mechanism](../references/nile/KOKORO_VOICE_WORKFLOW.md)
for detailed G2P/model/voice/caching/timing behavior, and the
[runtime source guide](../references/nile/tools/kokoro-runtime/README.md) for the
original checked Linux service. The eight English character presets and their
settings are in [the character bank](../references/nile/voice-bank/kokoro-characters-v1/profiles.json).
They are stock synthetic profiles, not personal voice clones or guarantees of
expressiveness. Individual audition audio is separately inventoried.

## Portable Kokoro reproduction

The source and setup specification are bundled; Python environments, weights and
voice tensors are not. The portable staging helper copies the pinned source into
a new runtime directory and prints the next commands. It never modifies the
installed skill or starts a service:

```sh
python3 scripts/kokoro_setup.py --runtime /absolute/work/nile-kokoro --stage
```

Use Python 3.12 and an isolated `uv` installation, then install the bundled frozen
CPU dependency graph. This is the complete upstream dependency resolver command,
not a claim that installing PyTorch alone completes Kokoro:

```sh
python3.12 -m venv /absolute/work/nile-kokoro/manager
/absolute/work/nile-kokoro/manager/bin/python -m pip install uv
UV_PROJECT_ENVIRONMENT=/absolute/work/nile-kokoro/venv \
  /absolute/work/nile-kokoro/manager/bin/uv sync \
  --project /absolute/work/nile-kokoro/source --frozen --extra cpu \
  --no-dev --no-install-project --python python3.12
```

For Windows, use `py -3.12 -m venv`, `Scripts\python.exe`/`Scripts\uv.exe` and
PowerShell `$env:UV_PROJECT_ENVIRONMENT = 'C:\absolute\runtime\venv'`.
The frozen source lock was technically tested on the captured Linux host;
Windows/macOS dependency resolution is not certified by this package.

After the model/voice download is authorized for this installation, explicitly
fetch and hash-check only the pinned base model and captured stock voice tensors:

```sh
python3 scripts/kokoro_setup.py --runtime /absolute/work/nile-kokoro --fetch-model --fetch-voices
python3 scripts/kokoro_setup.py --runtime /absolute/work/nile-kokoro --check
```

The helper verifies SHA-256 before accepting downloads and refuses to replace a
different existing file. It does not download tuner weights or enable voice
saving. A missing upstream file is a real failure: preserve the error, inspect
the pinned source and select a reviewed replacement instead of skipping hashes.
The model weighs about 327 MB; the exact stock-voice inventory is recorded in
`manifests/kokoro-assets.json`. Network fetching is not performed during packaging.

Each check and launch compares staged executable files and the runtime receipt
with the installed package's source manifest and pinned commit. Editing a staged
file and its `runtime.json` hash together is rejected. A deliberate source update
requires a reviewed package update and a fresh runtime; the receipt cannot approve it.

Start one foreground service with the generated safe configuration:

```sh
python3 scripts/kokoro_setup.py --runtime /absolute/work/nile-kokoro --serve
```

It uses that runtime's environment, binds only to `127.0.0.1:8880`, and keeps tuning,
local voice saving, debug endpoints, CORS and websocket speech disabled. Stop it
with Ctrl+C. The original Linux process controller is retained as reference but
is not a portable process manager. No boot service or routine is created.

Use a second terminal for a natural-speed audition after checking `/health`:

```sh
python3 scripts/kokoro_take.py --runtime /absolute/work/nile-kokoro \
  --input-file /absolute/work/my-film/line.txt --voice af_heart \
  --project /absolute/work/my-film
```

The portable adapter uses a verified runtime asset fingerprint in its request
cache, canonicalizes streaming WAV headers without changing PCM samples, checks
strict decoding and all spoken-token bounds, and writes immutable takes with
exact text/settings/provenance. It does not verify a remote server or arbitrary
process configuration; use the owned loopback launch route. Its output `words`
remain model-derived events, not a separate ASR audit or listening approval.

If the chosen words lie outside the measured WAV, retain the failed raw take and
regenerate/rewrite the line. Never clip words, fabricate timestamps, time-stretch
speech or label an unsupported language as accepted. The captured stock route
did not establish Indonesian narration support. Use authorized supplied speech
or another verified language-appropriate engine when the brief requires it.

## Measured captions

Use a JSON list of measured events, or an object containing `words`:

```json
{"words":[{"text":"Hello","start":0.08,"end":0.41},{"text":"there.","start":0.44,"end":0.93}]}
```

This is **example data**, not measured production timing. Export SRT only after
the real audio is measured:

```sh
python3 scripts/captions.py audio/take.words.json --duration 12.34 --output out/subtitles.srt
```

The helper rejects nonfinite, unordered and out-of-audio events. Semantic
grouping, pronunciation and subtitle safe areas still require review. Burn word
highlights from the same events in the renderer and export SRT from that same
recording; do not reuse a previous take's timing after changing text or voice.

## Mix and measure

Stage selected assets with attribution before rendering. The captured media
helper and source/license manifests are in `references/shared/media-library`.
Its original/CC0 construction scripts are available; restricted stock files are
inventoried rather than redistributed. Prefer a suitable cleared cached Pixabay
track where available, preserve Content ID/certificate status and embed stock
within the allowed finished film. Do not redistribute standalone stock audio.

Lay narration at measured sample positions, duck music for speech and trigger
physical effects at the actual contact. Preserve normal-speed source samples.
Mix dialogue, underscore, ambience and effects intentionally instead of treating
the presence of an audio stream as a complete soundtrack. Use two-pass loudness
normalization for a fixed production target, for example -16 LUFS / -1.5 dBTP,
then measure the actual AAC-encoded final MP4. The target must suit the brief.

```sh
ffmpeg -i out/mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -
ffmpeg -n -i out/picture.mp4 -i out/master.wav -map 0:v:0 -map 1:a:0 \
  -c:v copy -c:a aac -b:a 192k -movflags +faststart out/final.mp4
python3 scripts/verify_media.py out/final.mp4 --duration 60 --fps 30 \
  --require-audio --lufs-min -18 --lufs-max -14 --true-peak-max -1
```

Substitute the measured second-pass normalization parameters when mastering;
the first command is analysis, not a complete master. Do not use `-shortest` to
hide an underlength soundtrack or picture. Listen to the final mix when possible;
state unavailable listening or continuous-playback checks honestly.
