#!/usr/bin/env python3
"""Verify pinned reference entrypoints; optionally check remote revisions."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parent


def verify(manifest):
    failures = []
    for package in manifest["packages"]:
        if package["status"] != "available":
            continue
        repository = Path(package["path"])
        revision = subprocess.run(
            ["git", "-C", str(repository), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=10,
        )
        if revision.returncode or revision.stdout.strip() != package["commit"]:
            failures.append(f"Revision differs: {package['repo']}")
        for entry in package["references"]:
            path = repository / entry["relative_path"]
            if not path.is_file():
                failures.append(f"Missing reference: {path}")
            elif hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
                failures.append(f"Reference changed: {path}")
    return failures


def upstream(package):
    try:
        result = subprocess.run(
            ["git", "ls-remote", "https://github.com/" + package["repo"] + ".git", "HEAD"],
            capture_output=True, text=True, timeout=30,
        )
    except subprocess.TimeoutExpired:
        return {"repo": package["repo"], "status": "timeout"}
    if result.returncode:
        return {"repo": package["repo"], "status": "unavailable"}
    rows = result.stdout.splitlines()
    if not rows:
        return {"repo": package["repo"], "status": "no HEAD returned"}
    revision = rows[0].split()[0]
    return {
        "repo": package["repo"],
        "status": "unchanged" if revision == package.get("commit") else "review available revision",
        "upstream_commit": revision,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--updates", action="store_true", help="Check remote HEADs without updating files")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "references.json").read_text())
    failures = verify(manifest)
    report = {
        "mode": "reference only; no installations or workflow changes",
        "available_packages": sum(p["status"] == "available" for p in manifest["packages"]),
        "reference_entrypoints": sum(len(p.get("references", [])) for p in manifest["packages"]),
        "failures": failures,
    }
    if args.updates:
        with ThreadPoolExecutor(max_workers=4) as workers:
            report["upstream"] = list(workers.map(upstream, manifest["packages"]))
    print(json.dumps(report, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
