#!/usr/bin/env python3
"""Verify the source pin and base-model hashes before loading any weights."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "kokoro-fastapi"
PIN = "f2a5270d2ccd9590bc87e2393c774814f23fe7a1"
actual = subprocess.check_output(["git", "-C", str(SOURCE), "rev-parse", "HEAD"], text=True).strip()
if actual != PIN:
    raise RuntimeError("Unexpected Kokoro-FastAPI source revision")
changed = subprocess.check_output(["git", "-C", str(SOURCE), "diff", "--name-only", "HEAD"], text=True).strip()
if changed:
    raise RuntimeError(f"Reviewed source changed: {changed}")
EXPECTED = {
    "kokoro-v1_0.pth": "496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4",
    "config.json": "5abb01e2403b072bf03d04fde160443e209d7a0dad49a423be15196b9b43c17f",
}
for name, expected in EXPECTED.items():
    path = ROOT / "models/v1_0" / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise RuntimeError(f"Model integrity failed: {name}")
print(json.dumps({"source_pin": PIN, "base_model_hashes": "passed", "tuner": "disabled"}))
