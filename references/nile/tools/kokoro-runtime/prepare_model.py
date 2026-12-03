#!/usr/bin/env python3
"""Fetch only the reviewed, pinned base model; never enable reference tuning."""
import hashlib
import importlib.util
import json
import socket
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "kokoro-fastapi"
spec = importlib.util.spec_from_file_location(
    "reviewed_download", SOURCE / "docker/scripts/download_model.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
socket.setdefaulttimeout(60)
target = ROOT / "models/v1_0"
module.download_model(str(target))
checks = {}
for name, expected in module.EXPECTED_SHA256.items():
    path = target / name
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise RuntimeError(f"Refusing model with wrong checksum: {name}")
    checks[name] = {"sha256": digest, "bytes": path.stat().st_size}
print(json.dumps({"model_revision": module.BASE_URL, "files": checks}, indent=2))
