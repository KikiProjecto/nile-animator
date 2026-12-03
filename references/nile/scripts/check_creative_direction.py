#!/usr/bin/env python3
"""Read-only source, routing and preservation checks for Nile's craft integration."""

import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    failures = []
    counts = {}

    def check(value, message):
        if not value:
            failures.append(message)

    sources = json.loads((ROOT / "creative-direction/sources.json").read_text())
    counts["snapshot_files"] = 0
    counts["studied_snapshot_files"] = 0
    for repo in sources["reviewed_repositories"]:
        manifest = ROOT / repo["snapshot_manifest"]
        check(sha(manifest) == repo["snapshot_manifest_sha256"], f"Manifest changed: {manifest}")
        data = json.loads(manifest.read_text())
        check(data["commit"] == repo["commit"], f"Commit mismatch: {manifest}")
        for record in data["files"]:
            path = manifest.parent / record["path"]
            check(path.is_file() and sha(path) == record["sha256"], f"Snapshot mismatch: {path}")
            counts["snapshot_files"] += 1
        for record in repo["studied_files"]:
            path = manifest.parent / record["path"]
            check(path.is_file() and sha(path) == record["sha256"], f"Studied source mismatch: {path}")
            counts["studied_snapshot_files"] += 1
    for record in sources["local_sources"]:
        path = Path(record["path"])
        check(path.is_file() and sha(path) == record["sha256"], f"Local source mismatch: {path}")
    counts["local_source_records"] = len(sources["local_sources"])
    kokoro = sources["kokoro_mechanism"]
    for record in kokoro["files"]:
        path = ROOT / record["path"]
        check(path.is_file() and sha(path) == record["sha256"], f"Kokoro source changed: {path}")
    counts["kokoro_mechanism_files"] = len(kokoro["files"])
    install = json.loads((ROOT / kokoro["install_manifest"]).read_text())
    runtime = json.loads((ROOT / kokoro["runtime_evidence"]).read_text())
    check(install["source"]["commit"] == kokoro["source_commit"] == runtime["source_commit"],
          "Kokoro source and runtime revisions differ")
    check(install["runtime"]["base_url"] == "http://127.0.0.1:8880"
          and not install["runtime"]["tuner_enabled"] and runtime["cpu_only"],
          "Kokoro loopback/CPU/tuner contract changed")
    bridge = ROOT / "tools/kokoro-runtime"
    for filename, expected in install["bridge"]["hashes"].items():
        check(sha(bridge / filename) == expected, f"Kokoro bridge changed: {filename}")
    check(sha(bridge / "environment.sh") == install["bridge"]["environment_sha256"],
          "Kokoro environment changed")
    check(sha(bridge / "start.sh") == install["bridge"]["start_sha256"], "Kokoro launch changed")
    for record in install["model"]["files"].values():
        check(sha(Path(record["path"])) == record["sha256"], "Kokoro base-model/config hash mismatch")
    for record in runtime["samples"]:
        check(sha(Path(record["file"])) == record["sha256"], "Kokoro setup WAV changed")
        check(record["full_decode"] == "passed", "Kokoro retained setup decode did not pass")
    counts["kokoro_setup_samples"] = len(runtime["samples"])
    adapter = json.loads((ROOT / kokoro["adapter_evidence"]).read_text())
    check(adapter["status"] == "passed" and adapter["cached_reuse"]
          and adapter["out_of_bounds_spoken_event_rejected"], "Kokoro adapter evidence incomplete")

    resource_map = (ROOT / "creative-direction/resource-map.md").read_text()
    check(len(sources["requested_resources"]) == 16, "Requested-resource count changed; inspect coverage")
    for record in sources["requested_resources"]:
        check(record["url"] in resource_map, f"Resource missing route: {record['id']}")
    counts["requested_resources"] = len(sources["requested_resources"])

    packs = ["motion-ref-emalorenzo-three-agent-skills", "motion-ref-impertio-threejs-package",
             "motion-ref-freshtechbro-threejs-webgl", "motion-ref-maverick-animate-pack",
             "motion-ref-moh-cinematic-film"]
    pages = list((ROOT / "creative-direction").glob("*.md"))
    pages += [ROOT / "AGENTS.md", ROOT / "ANIMATOR_WORKFLOW.md", ROOT / "KOKORO_VOICE_WORKFLOW.md"]
    pages += [ROOT / ".agents/skills" / slug / "SKILL.md" for slug in packs]
    skill = ROOT / ".agents/skills/nile-creative-direction"
    check((skill / "SKILL.md").is_file(), "Consolidated craft skill not installed")
    if skill.is_dir():
        pages += list(skill.rglob("*.md"))
    counts["checked_local_links"] = 0
    for page in pages:
        if not page.is_file():
            failures.append(f"Required page missing: {page}")
            continue
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", page.read_text()):
            if re.match(r"^(https?|mailto):|^#", target):
                continue
            local = unquote(target.split("#", 1)[0].strip("<>"))
            if not local:
                continue
            path = page.parent / local
            check(path.exists(), f"Broken local link: {page.relative_to(ROOT)} -> {target}")
            counts["checked_local_links"] += 1

    workflow = (ROOT / "ANIMATOR_WORKFLOW.md").read_text()
    previous = (ROOT / ".openbot-memory/creative-direction-20261202/preimages/ANIMATOR_WORKFLOW.md").read_text()
    sequence = lambda text: re.findall(r"^[1-9]\. \*\*([^*]+)\*\*", text, re.M)
    check(sequence(workflow) == sequence(previous) and len(sequence(workflow)) == 9,
          "Nine production-stage headings changed")
    for phrase in ["full soundtrack", "creative-direction/README.md", "KOKORO_VOICE_WORKFLOW.md",
                   "/home/kiki/Outputs/nile-outputs/", "integrated loudness", "true peak"]:
        check(phrase in workflow, f"Workflow gate missing: {phrase}")
    lemo = (ROOT / ".agents/skills/lemo-opuscar/SKILL.md").read_text()
    check("/home/kiki/Videos/Nile/Final/" not in lemo, "Lemo wrapper has obsolete delivery path")
    check("/home/kiki/Outputs/nile-outputs/" in lemo, "Lemo wrapper delivery route missing")

    catalog = json.loads((ROOT / "animator-skills.json").read_text())
    rows = {row["slug"]: row for row in catalog["skills"]}
    for slug in packs + ["nile-creative-direction", "awesome-copywriting", "antislop-copywriting"]:
        check(slug in rows, f"Skill absent from catalog: {slug}")
    for record in catalog["skills"]:
        path = ROOT / record["workspace_path"]
        check(path.is_file() and sha(path) == record["sha256"], f"Catalog source mismatch: {path}")
    counts["catalog_records"] = len(rows)

    report = {"status": "passed" if not failures else "failed", "checks": counts, "failures": failures,
              "scope": "structural/source integrity only; no universal creative mastery or new renderer benchmark",
              "runtime_evidence": kokoro["runtime_evidence"],
              "adapter_evidence": kokoro["adapter_evidence"]}
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
