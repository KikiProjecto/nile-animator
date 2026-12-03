#!/usr/bin/env python3
"""Generate a checked English stock take using a reusable character profile."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


BANK = Path(__file__).resolve().parent
ROOT = BANK.parents[1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--profile")
    parser.add_argument("--language", choices=["en"])
    parser.add_argument("--project", type=Path)
    parser.add_argument("--input-file", type=Path)
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--speaker")
    args = parser.parse_args(argv)
    registry = json.loads((BANK / "profiles.json").read_text())
    if args.list:
        print(json.dumps(registry["profiles"], ensure_ascii=False, indent=2))
        return
    for field in ("profile", "language", "project", "input_file"):
        if getattr(args, field) is None:
            parser.error(f"--{field.replace('_', '-')} is required for generation")
    profile = next((item for item in registry["profiles"] if item["id"] == args.profile), None)
    if profile is None:
        parser.error(f"Unknown profile: {args.profile}")
    if profile["language"] != args.language or profile["human_clone"]:
        parser.error("Only English stock profiles are supported")
    voice = profile["voice"]
    if not re.fullmatch(r"[ab][fm]_[a-z0-9]+(?:_[a-z0-9]+)*", voice):
        parser.error("Profile does not identify a local English stock voice")
    asset = ROOT / "tools/kokoro-fastapi/api/src/voices/v1_0" / f"{voice}.pt"
    if hashlib.sha256(asset.read_bytes()).hexdigest() != profile["voice_asset_sha256"]:
        parser.error("Voice asset changed; reverify the character bank before generation")
    command = [
        sys.executable, str(ROOT / "scripts/kokoro_narration.py"),
        "--project", str(args.project), "--input-file", str(args.input_file),
        "--voice", voice, "--speed", str(profile["speed"]),
        "--start", str(args.start), "--speaker", args.speaker or args.profile,
        "--cue-id", args.input_file.stem,
    ]
    cue = json.loads(subprocess.check_output(command, text=True))
    cue.update(profile=args.profile, language=args.language, human_clone=False)
    print(json.dumps(cue, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
