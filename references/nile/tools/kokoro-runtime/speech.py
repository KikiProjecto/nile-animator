#!/usr/bin/env python3
"""Loopback-only Kokoro client; write speech and optional word timing atomically."""
import argparse
import base64
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = "http://127.0.0.1:8880"


def spoken_timestamps(timestamps):
    # Kokoro also times punctuation; a final period may extend beyond audio.
    # Preserve raw events separately and expose only spoken tokens to captions.
    return [event for event in timestamps if any(c.isalnum() for c in event["word"])]


def atomic_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"Preserving existing output: {path}")
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with temp.open("xb") as output:
            output.write(data)
        os.link(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def generate(text, voice, output, captions=False, speed=1.0):
    target = Path(output)
    if target.exists() or target.with_suffix(".json").exists():
        raise FileExistsError(f"Choose a new output name: {target}")
    body = {"model": "kokoro", "input": text, "voice": voice,
            "response_format": "wav", "speed": speed, "stream": False}
    endpoint = "/dev/captioned_speech" if captions else "/v1/audio/speech"
    request = urllib.request.Request(BASE_URL + endpoint, json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    start = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            payload = response.read()
            content_type = response.headers.get("content-type", "")
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"Kokoro {error.code}: {error.read(2048).decode(errors='replace')}") from error
    elapsed = time.monotonic() - start
    timestamps = None
    raw_timestamps = None
    if captions:
        data = json.loads(payload)
        raw_timestamps = data["timestamps"]
        timestamps = spoken_timestamps(raw_timestamps)
        audio = base64.b64decode(data["audio"], validate=True)
    else:
        if not content_type.startswith("audio/"):
            raise RuntimeError(f"Unexpected response content type: {content_type}")
        audio = payload
    if len(audio) < 100 or audio[:4] != b"RIFF":
        raise RuntimeError("Response is not a usable WAV")
    result = {"engine": "Kokoro-FastAPI", "endpoint": endpoint,
              "input": text, "voice": voice, "speed": speed,
              "elapsed_seconds": round(elapsed, 6), "timestamps": timestamps,
              "raw_timestamps": raw_timestamps,
              "timestamp_policy": "punctuation-only events excluded; raw events retained",
              "human_listening": "unchecked", "reference_tuning": "disabled"}
    atomic_write(target, audio)
    atomic_write(target.with_suffix(".json"), json.dumps(result, indent=2).encode())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", help="Text to speak; use --input-file for full scripts")
    parser.add_argument("--input-file", type=Path)
    parser.add_argument("--voice", default="af_heart")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--captions", action="store_true")
    parser.add_argument("--speed", type=float, default=1.0)
    args = parser.parse_args()
    if bool(args.text) == bool(args.input_file):
        parser.error("Pass exactly one of --text or --input-file")
    if not 0.5 <= args.speed <= 2.0:
        parser.error("Use a speech speed between 0.5 and 2.0")
    text = args.input_file.read_text() if args.input_file else args.text
    result = generate(text, args.voice, args.output, args.captions, args.speed)
    print(json.dumps({"output": str(args.output), "voice": args.voice,
                      "elapsed_seconds": result["elapsed_seconds"],
                      "timing_events": len(result["timestamps"] or [])}))


if __name__ == "__main__":
    main()
