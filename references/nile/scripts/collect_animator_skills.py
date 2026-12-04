#!/usr/bin/env python3
"""Discover animator skills; --apply links missing skills and writes the catalog."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


WORKSPACE = Path(__file__).resolve().parents[1]
GLOBAL = Path.home() / ".claude/skills"
LOCAL = WORKSPACE / ".agents/skills"
EXPLICIT = set("""
animate animate-expo animation-performance animation-principles animation-vocabulary animator-free-media
apple-design ask-emil choreograph emil-design-eng find-animation-opportunities
gestures improve-animations learn-taste mobile-native morphing-icons
remove-animations review-animations vercel-react-view-transitions
motion-animation-style motion-broll motion-graphics motion-video-director
lemo-opuscar animation-libraries rea-video cartoon-3d-short shorts-captions minecraft-shorts minecraft-story cartoon-shorts-kit motion-canvas
directing-stickman-videos creative-effects
explainer-default explainer-engaging explainer-high-energy pixel2motion
breakdown dan-koe graph kurzgesagt low-poly map-route minecraft
minimalistic-graphics stick-figure zach-3d-films zach-d-films
audio-design gamedev-audio procedural-audio sound-effects
9router-stt 9router-tts 9router-video 9router-image 9router
media-use figma reverse-any-video style-sampling slideshow slidev
object-separation text-to-lottie object-to-threejs-procedural
blender-motion-state-inspection fal-3d camera-systems shader-programming
create-game-assets anatomy ascii-art hatch-pet pixijs-rendering
awesome-content-campaign awesome-content-repurpose awesome-content-voice awesome-copywriting antislop-copywriting nile-creative-direction
brandkit better-typography ui-typography typeset style-sampling
frontend-design design-motion make-interfaces-feel-better imagegen
imagegen-frontend-web imagegen-frontend-mobile firecrawl firecrawl-search
bevy godot-3d-essentials unity-quickstart xingchi-3d-games
xingchi-blender-motion-state-inspection xingchi-fal-3d xingchi-game-art
xingchi-game-audio xingchi-hatch-pet xingchi-procedural-audio
xingchi-threejs xingchi-threejs-lighting xingchi-unity-quickstart
gamedev-physics gamedev-wgpu-rendering
""".split())
PREFIXES = ("scenario", "threejs", "remotion", "hyperframes", "motion-ref-", "blender-")
EXCLUDED = set("""
scenario-admin-analytics scenario-team-admin scenario-report scenario-task-tracking
scenario-godot-multiplayer scenario-roblox-data scenario-roblox-networking
scenario-roblox-monetization
""".split())
ENGINE = re.compile(r"^(bevy|godot|unity|unreal)-.*(animat|audio|camera|capture|render|vfx|voxel|material|shader|texture|physics|asset|lighting|niagara)")


def category(slug):
    if slug.startswith("motion-ref-"):
        return "Imported animation, motion and video references"
    if slug.startswith(("scenario-blender", "scenario-maya", "scenario-unity", "scenario-unreal", "scenario-godot", "scenario-roblox", "scenario-zbrush", "scenario-3d")) or slug.startswith(("blender-", "threejs", "bevy", "godot", "unity", "unreal", "xingchi")) or slug in {"object-to-threejs-procedural", "blender-motion-state-inspection", "camera-systems", "shader-programming", "fal-3d", "gamedev-physics", "gamedev-wgpu-rendering"}:
        return "3D, characters, cameras and engines"
    if re.search(r"audio|sound|caption|elevenlabs|sonilo|tts|stt|minimax-music", slug) or slug == "animator-free-media":
        return "Narration, captions, music and sound"
    if slug.startswith("awesome-content-") or slug in {"awesome-copywriting", "antislop-copywriting", "nile-creative-direction", "scenario-ugc", "scenario-video-ads", "scenario-ad-variants", "scenario-game-ua-ads", "scenario-thumbnails", "scenario-reel-recast"}:
        return "Short-video hooks, marketing and repurposing"
    if slug.startswith(("remotion", "hyperframes")) or slug in {"lemo-opuscar", "directing-stickman-videos", "figma", "media-use", "reverse-any-video", "slideshow", "slidev", "remotion-to-hyperframes"}:
        return "Video production, editing and rendering"
    if slug.startswith(("scenario", "9router")):
        return "AI generation and asset workflows"
    if slug.startswith(("motion", "explainer")) or slug in {"creative-effects", "pixel2motion", "breakdown", "dan-koe", "graph", "kurzgesagt", "low-poly", "map-route", "minecraft", "minimalistic-graphics", "stick-figure", "zach-3d-films", "zach-d-films"}:
        return "Visual styles, explainers and motion graphics"
    if re.search(r"animat|choreograph|gesture|morph|apple|emil|mobile-native|view-transitions", slug):
        return "Motion craft, interaction and performance"
    return "Design, assets and research support"


def description(path):
    text = path.read_text(encoding="utf-8")
    header = text.split("---", 2)[1] if text.startswith("---") else ""
    match = re.search(r"^description:\s*(.*(?:\n[ \t]+[^\n]*)*)", header, re.M)
    value = re.sub(r"\s+", " ", match.group(1)).strip(" \"'|>-") if match else ""
    if not value:
        raise ValueError(f"Missing skill description: {path}")
    return value


def discover():
    found = {}
    broken = []
    for root in (GLOBAL, WORKSPACE / ".claude/skills", LOCAL):
        if not root.is_dir():
            continue
        for entry in sorted(root.iterdir()):
            slug = entry.name
            if slug in EXCLUDED:
                continue
            if not (slug in EXPLICIT or slug.startswith(PREFIXES) or ENGINE.search(slug)):
                continue
            skill = entry / "SKILL.md"
            if not skill.is_file():
                broken.append(str(skill))
                continue
            found[slug] = skill
    return found, broken


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    found, broken = discover()
    if broken:
        raise SystemExit("Broken relevant skills; no changes made:\n" + "\n".join(broken))
    descriptions = {slug: description(path) for slug, path in found.items()}
    if args.apply:
        LOCAL.mkdir(parents=True, exist_ok=True)
    additions = []
    for slug, path in sorted(found.items()):
        destination = LOCAL / slug
        if not destination.exists() and not destination.is_symlink():
            additions.append(slug)
            if args.apply:
                destination.symlink_to(path.parent.resolve(), target_is_directory=True)
    if args.apply:
        rows = []
        source_names = {}
        for slug, source in sorted(found.items()):
            installed = LOCAL / slug / "SKILL.md"
            resolved = str(installed.resolve(strict=True))
            alias_of = source_names.get(resolved)
            source_names.setdefault(resolved, slug)
            rows.append({
                "slug": slug,
                "category": category(slug),
                "description": descriptions[slug],
                "workspace_path": str(installed.relative_to(WORKSPACE)),
                "resolved_path": resolved,
                "alias_of": alias_of,
                "sha256": hashlib.sha256(installed.read_bytes()).hexdigest(),
                "access": "Provider/service required; not runtime-verified" if slug.startswith(("scenario", "9router")) else "Instructions available; check runtime and licensing per task",
            })
        catalog = WORKSPACE / "animator-skills.json"
        catalog.write_text(json.dumps({"schema_version": 1, "scope": "Relevant installed local skills; not an exhaustive internet catalog", "distinct_sources": len(source_names), "named_entries": len(rows), "skills": rows}, indent=2) + "\n")
        lines = ["# Animator skill catalog", "", f"{len(source_names)} distinct skill sources, available through {len(rows)} named entries in `.agents/skills/` (including source aliases).", "", "Global sources remain in `~/.claude/skills` (also `~/.agents/skills`). Existing workspace variants take precedence. New links retain complete source directories, references and assets. Third-party skill scripts were not executed as part of this collection.", "", "This is an inventory of instructions, not proof that every renderer, provider, model, license or account is ready. Scenario and 9Router workflows require their own configured services. Viral techniques do not guarantee reach.", "", "Production workflow: [ANIMATOR_WORKFLOW.md](ANIMATOR_WORKFLOW.md). Machine-readable catalog: [animator-skills.json](animator-skills.json). Refresh: `python3 scripts/collect_animator_skills.py --apply` (no argument previews missing links).", ""]
        for group in sorted({row["category"] for row in rows}):
            members = [row for row in rows if row["category"] == group]
            lines += [f"## {group} ({len(members)})", ""]
            for row in members:
                summary = row["description"].replace("\n", " ")
                alias_note = f" (source alias of `{row['alias_of']}`)" if row["alias_of"] else ""
                lines.append(f"- [{row['slug']}]({row['workspace_path']}){alias_note} — {summary}")
            lines.append("")
        (WORKSPACE / "ANIMATOR_SKILLS.md").write_text("\n".join(lines))
    print(json.dumps({"mode": "applied" if args.apply else "preview", "skills": len(found), "new_links": len(additions), "categories": dict(sorted(Counter(category(slug) for slug in found).items())), "new_slugs": additions}, indent=2))


if __name__ == "__main__":
    main()
