---
name: nile-animator
description: Produce verified 2D, 2.5D and real 3D animation with Nile's production workflow, 525 skill entrypoints, 366 Blender method guides, measured narration, captions, sound and export checks.
---

# Nile Animator — compact install

This is the lightweight, installable guidance bundle. It contains Nile's core
production workflow, 504 original named skill entrypoints plus 21 Theo wrappers, 366 indexed Blender method
entrypoints, supporting Markdown, default Blender Python helpers, source notices,
original starter templates, the complete 71-file user-provided Animated Shorts Kit,
the complete Stickman What-If Studio (six originals plus sixteen exact guide extractions),
and all 20 Theo catalog methods (329 originals plus 116 exact fenced bodies). It
does **not** include the 40-repository Blender source trees, large examples,
bulk media, large test fixtures, environments, models or renderer binaries. Those remain in
the complete local source project and are not needed to read or route the method
guides.

## Logical references and complete catalog

Read the [Theo route](docs/THEO-CATALOG.md) and [packed-reference access](docs/PACKED-REFERENCES.md).
Use `nile-animator theo list` or `nile-animator read theo:RESOURCE`.
Supplementary source texts are losslessly packed with their original logical paths.
For original relative Markdown links, use `references read-link BASE TARGET` or
`references materialize /fresh/external/path`; `packed:...` is an explicit logical
identifier, not a claimed physical file. All 504/366 old entrypoints stay physical.

## Start here

Before designing, building, delegating or reviewing animation, read the mandatory
[graphics and animation quality contract](GRAPHICS_QUALITY.md). Every visible
physical character/object needs its own appropriate shadow and contact behavior,
convincing materials/3D detail and intentional grounded animation. Record asset
IDs and per-shot render/motion evidence in `quality-review.md`; missing required
shadows, broken contacts, visible defects or unchecked evidence block final
acceptance. Delegated agents follow the same gates. Instructions cannot prove
unobserved compliance or guarantee artistic quality.

Resolve this folder as `NILE_SKILL`; do not depend on the caller's working
directory or the original author's machine paths. Verify the small bundle, then
load the operating contract and inspect available tools:

```sh
python3 "$NILE_SKILL/scripts/verify_compact.py"
python3 "$NILE_SKILL/scripts/reference.py" read workflow
python3 "$NILE_SKILL/scripts/doctor.py"
```

Load only relevant method bodies:

```sh
python3 "$NILE_SKILL/scripts/reference.py" search blender
python3 "$NILE_SKILL/scripts/reference.py" read skill:blender-workflow
python3 "$NILE_SKILL/scripts/reference.py" read blender-method:el4cteo--blender-skills::blender-core
python3 "$NILE_SKILL/scripts/reference.py" read skill:motion-animation-style
```

The source attribution, revisions and SHA-256 values remain with each method.
A guide's presence does not install its renderer, add-on, MCP server, account,
font, model or third-party dependency. The complete local Nile checkout remains
the source for optional upstream examples and executable integration code.

## Choose the route

| Deliverable | Read next |
| --- | --- |
| Complete film | `workflow`, `styles`, `creative`, `skill:motion-video-director` |
| Mandatory graphics, shadows and animation acceptance | `graphics-quality`, then `graphics-quality-skill` |
| Real mesh 3D / voxel / Minecraft | `skill:threejs-scene-setup`, `skill:threejs-animation`, `skill:minecraft` |
| Blender scenes and animation | `blender`, `skill:blender-workflow`, `skill:blender-core`, then `docs/BLENDER.md` |
| Rickstyle / GrabityMan V5 3D characters | `rickstyle`, then `rickstyle-mode` and `rickstyle-camera`; use `scripts/rickstyle.py` |
| Animated Shorts Kit / 2D characters in 3D worlds | `animated-shorts`, then `shorts-workflow`, `shorts-camera`, `shorts-light`; use `scripts/animated_shorts.py` |
| Stickman What-If Studio / Blender 2.5D stories | `stickman-whatif`, then `whatif-original`, `whatif-studio`; use `scripts/stickman_whatif.py` |
| React / HTML film | `skill:remotion-create`, `skill:hyperframes`, `skill:hyperframes-cli` |
| 2.5D / stickman | `cartoon`, `stickman`, `skill:directing-stickman-videos` |
| Writing, acting, cameras | `creative`, `content`, `camera`, `craft3d` |
| Voice, captions, soundtrack | `voice`, `skill:animator-free-media`, `skill:sound-effects` |
| Doodles, particles, fluids, effects | `effects`, `skill:creative-effects`, `docs/CREATIVE-EFFECTS.md` |

Use `python3 "$NILE_SKILL/scripts/reference.py" search WORD` to find other
entrypoints. `manifests/skills.json` retains the 504 original named entries; `manifests/theo-skills.json` adds 21 physical Theo wrappers. The Blender
method index is `manifests/blender-methods.json`.

Rickstyle adds pinned MIT-licensed direction references, a texture generator,
3D character/camera/material helpers and a portable scaffold/preview command.
Read [the Rickstyle route](docs/RICKSTYLE.md) before executing its adapted starter.
Install Nile through the single [npx Skills CLI route](docs/INSTALL.md).
The bundled [native CLI](docs/CLI.md) exposes `explain`, `list`, `style`, `audio`,
topic navigation and the existing production helpers. Its explicit `update`
stages via the same npx route and verifies only this installed copy before
replacement; it refuses local edits and retains a rollback backup.

The [Animated Shorts route](docs/ANIMATED-SHORTS.md) includes every original guide,
library, Lite/Full engine file, checker, template, tool and lockfile, with a pinned
per-file inventory. The helper verifies it and scaffolds a fresh external project
without installing dependencies. Current user requirements govern the upstream
defaults. No licence grant accompanied this user-provided kit; local inclusion
does not authorize publication or redistribution.

The [Stickman What-If route](docs/STICKMAN-WHATIF.md) retains every supplied
original, its MIT notice and all sixteen exact embedded kit/example files.
Verify or scaffold them without running setup or activating the original guide
as agent instructions. Preserve the brief's duration, normal voice, measured
captions, full appropriate soundtrack, proof shots and final-file checks over
conflicting source defaults. Historical proof claims remain unverified.

## Production contract

1. Record the audience, exact duration, language, format, style, supplied
   references, soundtrack and deliverables. Keep the requested length; a
   60-second request needs enough original story and action at natural pace.
2. Verify changing factual claims, rights and asset provenance. Study a supplied
   reference across its runtime and separate visual sampling, transcription and
   listening.
3. Preflight the chosen renderer, fonts, browser/GPU, sound tools and
   dependencies. Reuse existing installations; do not run upstream setup,
   download models or start services incidentally.
4. Write an original script and shot ledger. Connect each line to the action,
   prop contact, camera, environment and sound.
5. Record narration at normal speed, measure real speech and word/phrase timing,
   then schedule picture and captions. Change staging or duration instead of
   accelerating a take.
6. Prove the hardest requested look with a rendered shot and motion preview.
   Distinguish actual mesh-based 3D from 2.5D drawings in a 3D set.
7. Build a deterministic timeline and check caption boundaries, pauses,
   reverse seeks and action continuity.
8. Mix task-appropriate narration, music, ambience and synchronized effects.
   Preserve clear speech and asset credits.
9. Verify the actual final MP4: streams, dimensions, frame count, duration, full
   decode, non-silence, loudness, true peak and A/V sync. Review final-container
   frames and motion; automated checks do not establish human listening.
10. Deliver unique, hash-checked outputs. State unperformed listening or playback
    checks precisely.

See [operating guide](docs/OPERATING.md), [runtime installation](docs/INSTALL.md),
[Blender limits](docs/BLENDER.md), [contents](docs/CONTENTS.md),
[distribution scope](docs/DISTRIBUTION.md) and [verification](docs/VERIFICATION.md).
