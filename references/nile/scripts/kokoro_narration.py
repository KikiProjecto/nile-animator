#!/usr/bin/env python3
"""Generate or reuse a local Kokoro take and emit Nile-compatible cue timing."""

import argparse
import ast
import fcntl
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import wave


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "tools/kokoro-runtime"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def runtime_identity(install):
    for name, expected in [("environment.sh", install["bridge"]["environment_sha256"]),
                           ("start.sh", install["bridge"]["start_sha256"]),
                           ("service.py", install["bridge"]["hashes"]["service.py"])]:
        if sha(RUNTIME / name) != expected:
            raise RuntimeError("Runtime controls changed; reverify before generating")
    status = json.loads(subprocess.check_output([
        "python3", str(RUNTIME / "service.py"), "status"
    ], text=True))
    if status.get("state") != "running" or not status.get("healthy"):
        raise RuntimeError("Start the owned Kokoro service and wait for healthy status")
    source = ROOT / "tools/kokoro-fastapi"
    if (source / ".env").exists():
        raise RuntimeError("An unreviewed source .env exists; inspect configuration first")
    config = source / "api/src/core/config.py"
    tree = ast.parse(config.read_text())
    settings = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Settings")
    names = {node.target.id.upper() for node in settings.body
             if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)}
    # Capture only relevant non-secret settings; never persist the process environment.
    overlays = {}
    for entry in Path(f"/proc/{status['pid']}/environ").read_bytes().split(b"\0"):
        key, separator, value = entry.partition(b"=")
        name = key.decode(errors="replace").upper()
        if not separator or name not in names:
            continue
        if name == "API_KEYS":
            if value not in {b"", b"[]"}:
                raise RuntimeError("Authenticated configuration differs from the checked local route")
            continue
        overlays[name] = value.decode(errors="replace")
    voices = source / "api/src/voices/v1_0"
    required = {"HOST": "127.0.0.1", "PORT": "8880", "USE_GPU": "false", "DEVICE_TYPE": "cpu",
                "VOICES_DIR": str(voices), "MODEL_DIR": str(RUNTIME / "models"),
                "ENABLE_INNO_TUNER": "false", "ALLOW_LOCAL_VOICE_SAVING": "false"}
    if any(overlays.get(name) != value for name, value in required.items()):
        raise RuntimeError("Active service differs from the checked CPU/voice/model/tuning route")
    voice_hashes = {str(path.relative_to(voices)): sha(path) for path in sorted(voices.rglob("*.pt"))}
    if not voice_hashes:
        raise RuntimeError("No reviewed voice assets found")
    fingerprint = {"environment_sha256": sha(RUNTIME / "environment.sh"),
                   "start_sha256": sha(RUNTIME / "start.sh"), "settings_source_sha256": sha(config),
                   "settings_overlay_sha256": hashlib.sha256(json.dumps(overlays, sort_keys=True).encode()).hexdigest(),
                   "voice_assets": voice_hashes}
    return fingerprint


def canonical_wav(source, target):
    """Repack streamed PCM into a seekable WAV, retaining every source sample."""
    temp = target.with_name(target.name + ".canonical.tmp")
    digest = hashlib.sha256()
    samples = 0
    try:
        with wave.open(str(source), "rb") as incoming, wave.open(str(temp), "wb") as output:
            if (incoming.getnchannels(), incoming.getsampwidth(), incoming.getframerate(), incoming.getcomptype()) != (1, 2, 24000, "NONE"):
                raise ValueError("Unexpected response PCM format")
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(24000)
            while data := incoming.readframes(65536):
                if len(data) % 2:
                    raise ValueError("Truncated PCM sample in response")
                digest.update(data)
                samples += len(data) // 2
                output.writeframesraw(data)
        if not samples:
            raise ValueError("No PCM samples in response")
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(temp),
                        "-f", "null", "-"], check=True, capture_output=True)
        # Exclusive publication preserves prior files, including on interrupted attempts.
        with target.open("xb") as handle:
            handle.write(temp.read_bytes())
        return {"pcm_sha256": digest.hexdigest(), "samples": samples,
                "container_repacked_without_sample_changes": True, "strict_full_decode": "passed"}
    finally:
        temp.unlink(missing_ok=True)


def validate_take(audio, metadata):
    # Streaming WAV headers may use sentinel lengths; measure the actual file.
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=channels,sample_rate", "-of", "json", str(audio)
    ], text=True))
    duration = float(probe["format"]["duration"])
    stream = probe["streams"][0]
    if stream["channels"] != 1 or int(stream["sample_rate"]) != 24000:
        raise ValueError("Expected the checked mono 24 kHz Kokoro WAV contract")
    if not math.isfinite(duration) or not duration > 0:
        raise ValueError("Empty audio take")
    data = json.loads(metadata.read_text())
    events = data.get("timestamps")
    if not isinstance(events, list) or not events:
        raise ValueError("Measured spoken-token timestamps are required")
    words = []
    previous_start = -1.0
    previous_end = -1.0
    for event in events:
        text = event.get("word")
        start, end = event.get("start_time"), event.get("end_time")
        if (not isinstance(text, str) or not any(c.isalnum() for c in text)
                or not isinstance(start, (int, float)) or not isinstance(end, (int, float))
                or not math.isfinite(start) or not math.isfinite(end)
                or not 0 <= start <= end <= duration
                or start < previous_start or end < previous_end):
            raise ValueError("Invalid or out-of-audio timing; inspect raw events before captioning")
        words.append({"text": text, "start": start, "end": end})
        previous_start, previous_end = start, end
    return data, duration, words


def get_take(project, text, voice, speed):
    client_path = RUNTIME / "speech.py"
    install_path = RUNTIME / "manifest.json"
    if not install_path.is_file():
        raise RuntimeError("Checked Kokoro installation manifest missing; finish setup first")
    install = json.loads(install_path.read_text())
    source_commit = install["source"]["commit"]
    model_hashes = {name: value["sha256"] for name, value in install["model"]["files"].items()}
    if sha(client_path) != install["bridge"]["hashes"]["speech.py"]:
        raise RuntimeError("Kokoro client changed since install verification; inspect and reverify it")
    identity = runtime_identity(install)
    request = {"engine": "Kokoro-FastAPI", "source_commit": source_commit,
               "model_hashes": model_hashes, "client_sha256": sha(client_path),
               "runtime_identity": identity,
               "text": text, "voice": voice, "speed": speed,
               "captions": True, "adapter_schema": 2}
    key = hashlib.sha256(json.dumps(request, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    cache = project / "audio/kokoro"
    cache.mkdir(parents=True, exist_ok=True)
    audio, metadata, receipt = [cache / (key + suffix) for suffix in [".wav", ".json", ".ready.json"]]
    with (cache / (key + ".lock")).open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        cache_hit = receipt.is_file()
        if cache_hit:
            record = json.loads(receipt.read_text())
            if (record["request"] != request or not audio.is_file() or not metadata.is_file()
                    or sha(audio) != record["audio_sha256"]
                    or sha(metadata) != record["metadata_sha256"]):
                raise RuntimeError("Cached take changed; preserve it and choose a new take")
        else:
            if audio.exists() or metadata.exists():
                raise RuntimeError("Incomplete earlier take preserved; inspect it before retrying")
            subprocess.run(["python3", str(RUNTIME / "verify_install.py")], check=True, capture_output=True)
            spec = importlib.util.spec_from_file_location("nile_kokoro_client", client_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            raw_audio = cache / (key + ".response.wav")
            module.generate(text, voice, raw_audio, captions=True, speed=speed)
            container = canonical_wav(raw_audio, audio)
            raw_metadata = json.loads(raw_audio.with_suffix(".json").read_text())
            raw_metadata["container_check"] = container
            raw_metadata["raw_response_sha256"] = sha(raw_audio)
            module.atomic_write(metadata, (json.dumps(raw_metadata, indent=2) + "\n").encode())
        data, duration, words = validate_take(audio, metadata)
        if data["input"] != text or data["voice"] != voice or data["speed"] != speed:
            raise RuntimeError("Take metadata does not match requested performance")
        if not cache_hit:
            record = {"request": request, "audio_sha256": sha(audio),
                      "metadata_sha256": sha(metadata), "duration_seconds": duration,
                      "timing_events": len(words), "listening": "unchecked"}
            module.atomic_write(receipt, (json.dumps(record, indent=2) + "\n").encode())
        return audio, data, duration, words, key, cache_hit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--input-file", type=Path, required=True)
    parser.add_argument("--voice", default="af_heart")
    parser.add_argument("--speed", type=float, default=1.0)
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--speaker", default="narrator")
    parser.add_argument("--cue-id", default="narration")
    args = parser.parse_args()
    if not math.isfinite(args.speed) or not 0.5 <= args.speed <= 2.0:
        parser.error("Speed must be finite and between 0.5 and 2.0")
    if not math.isfinite(args.start) or args.start < 0:
        parser.error("Cue start must be finite and nonnegative")
    text = args.input_file.read_text().strip()
    if not text:
        parser.error("Narration text is empty")
    project = args.project.resolve()
    audio, data, duration, words, key, hit = get_take(project, text, args.voice, args.speed)
    cue = {"id": args.cue_id, "speaker": args.speaker, "text": text,
           "voice": args.voice, "speed": args.speed, "start": args.start,
           "end": args.start + duration,
           "words": [{"text": word["text"], "start": args.start + word["start"],
                      "end": args.start + word["end"]} for word in words],
           "source": str(audio.relative_to(project)), "request_sha256": key,
           "boundary_type": "Kokoro model-derived spoken-token timings",
           "human_listening": "unchecked", "cache_hit": hit,
           "generation_seconds": data["elapsed_seconds"]}
    print(json.dumps(cue, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
