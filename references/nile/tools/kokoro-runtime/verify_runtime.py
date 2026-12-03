#!/usr/bin/env python3
"""Verify retained setup auditions without requesting any new speech."""
import hashlib
import importlib.metadata as md
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

from speech import spoken_timestamps

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT.parents[1] / ".openbot-memory/kokoro-setup-20261202"
records = []
for path in sorted(EVIDENCE.glob("*.wav")):
    audio, rate = sf.read(path, dtype="float32", always_2d=True)
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration:stream=codec_name,sample_rate,channels",
                            "-of", "json", str(path)], capture_output=True, text=True, check=True)
    decoded = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path),
                              "-f", "null", "-"], capture_output=True, text=True)
    assert decoded.returncode == 0, decoded.stderr
    metadata = json.loads(path.with_suffix(".json").read_text())
    duration = len(audio) / rate
    assert duration > 1 and np.isfinite(audio).all() and float(np.max(np.abs(audio))) > 0.02
    assert float(np.max(np.abs(audio))) <= 1
    raw = metadata.get("raw_timestamps") or metadata.get("timestamps") or []
    timing = spoken_timestamps(raw)
    if timing:
        assert all(0 <= e["start_time"] <= e["end_time"] <= duration for e in timing)
        assert all(b["start_time"] >= a["start_time"] for a, b in zip(timing, timing[1:]))
    records.append({
        "file": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "voice": metadata["voice"], "duration_seconds": duration,
        "sample_rate": rate, "channels": audio.shape[1],
        "generation_seconds": metadata["elapsed_seconds"],
        "real_time_factor": metadata["elapsed_seconds"] / duration,
        "rms_dbfs": float(20 * np.log10(np.sqrt(np.mean(audio * audio)))),
        "sample_peak_dbfs": float(20 * np.log10(np.max(np.abs(audio)))),
        "full_decode": "passed", "ffprobe": json.loads(probe.stdout),
        "raw_timing_events": len(raw), "spoken_timing_events": len(timing),
        "raw_timing_overhang_seconds": max(0, max((e["end_time"] for e in raw), default=0) - duration),
        "spoken_timing_within_audio_bounds": True if timing else None,
    })

base = "http://127.0.0.1:8880"
with urllib.request.urlopen(base + "/health") as response:
    health = json.load(response)
assert health == {"status": "healthy"}
with urllib.request.urlopen(base + "/v1/audio/voices") as response:
    voices = json.load(response)
(EVIDENCE / "voices.json").write_text(json.dumps(voices, indent=2))
with urllib.request.urlopen(base + "/openapi.json") as response:
    api = json.load(response)
(EVIDENCE / "openapi.json").write_text(json.dumps(api, indent=2))
boundary = "kokoro-setup-boundary"
body = (f'--{boundary}\r\nContent-Disposition: form-data; name="audio"; filename="empty.wav"'
        f'\r\nContent-Type: audio/wav\r\n\r\n\r\n--{boundary}--\r\n').encode()
request = urllib.request.Request(base + "/dev/tune", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
try:
    urllib.request.urlopen(request)
    raise AssertionError("Tuner unexpectedly accepted request")
except urllib.error.HTTPError as error:
    disabled = {"status": error.code, "body": json.loads(error.read())}
    assert error.code == 403
source = ROOT.parent / "kokoro-fastapi"
assert not subprocess.check_output(["git", "-C", str(source), "status", "--porcelain"], text=True)
versions = {name: md.version(name) for name in ["torch", "kokoro", "misaki", "fastapi", "starlette",
                                              "uvicorn", "spacy", "numpy", "soundfile", "transformers", "inno-kokoro"]}
assert "+cpu" in versions["torch"]
report = {
    "status": "technical_smoke_passed_human_audition_unchecked",
    "source_release": "v0.10.0", "source_commit": "f2a5270d2ccd9590bc87e2393c774814f23fe7a1",
    "source_clean": True, "python": sys.version, "dependencies": versions,
    "cpu_only": True, "health": health, "voice_count": len(voices["voices"]),
    "default_voice": voices["default_voice"], "samples": records,
    "tuner_disabled_check": disabled,
    "limits": [
        "Only American English stock/blended speech tested; other listed languages not tested.",
        "Human listening, acting quality, pronunciation and production load unchecked.",
        "Raw punctuation timing extended past audio; bridge excludes punctuation-only events and retains originals.",
        "Model-derived word timing still requires semantic caption review per production.",
        "Reference tuning disabled; no human reference supplied; tuning is not exact cloning.",
        "Existing film audio was not replaced.",
    ],
}
(EVIDENCE / "verification.json").write_text(json.dumps(report, indent=2))
(EVIDENCE / "dependencies.json").write_text(json.dumps(sorted([
    {"name": distribution.metadata["Name"], "version": distribution.version,
     "license": distribution.metadata.get("License-Expression") or distribution.metadata.get("License")}
    for distribution in md.distributions()], key=lambda d: d["name"].lower()), indent=2))
print(json.dumps(report, indent=2))
