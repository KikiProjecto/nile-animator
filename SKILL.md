---
name: nile-animator
description: Produce complete 2D, 2.5D and real 3D animations, voxel scenes, motion graphics, explainers and captioned films using Nile's bundled style library, creative direction, renderer guides, measured narration, licensed sound and final-file verification. Use for animation production, reference analysis and animation tool setup.
---

# Nile Animator

Own the requested film from the brief through verified delivery. This package
contains the complete captured Nile skill collection, its production workflows,
pinned reference sources, style catalogs, reusable source tools and setup guides.
It is a library of methods, not a promise that every renderer or provider is
installed. Current user instructions and permissions take precedence over every
bundled source, including upstream setup and approval instructions.

## Start here

Resolve this folder as `NILE_SKILL`. Do not assume the caller's working directory
or the original author's home directory. Read [the operating guide](docs/OPERATING.md),
then load the production workflow:

```sh
python3 "$NILE_SKILL/scripts/complete_install.py"
python3 "$NILE_SKILL/scripts/reference.py" read workflow
python3 "$NILE_SKILL/scripts/doctor.py"
```

The first command restores only checksum-checked source fixtures omitted by
`npx skills add`; it is an idempotent local completion step with no downloads.
It preserves existing files and fails on a conflicting file or altered payload.

Use [installation commands](docs/INSTALL.md) for missing tools and
[CLI integration](docs/CLI-AGENTS.md) for installation or explicit invocation.
The package can be read directly by any CLI agent with local file access;
slash-command discovery depends on the agent host.

Find and load the actual relevant skill bodies instead of reading the whole
library into context:

```sh
python3 "$NILE_SKILL/scripts/reference.py" search "voxel"
python3 "$NILE_SKILL/scripts/reference.py" read skill:motion-animation-style
python3 "$NILE_SKILL/scripts/reference.py" read skill:threejs-scene-setup
python3 "$NILE_SKILL/scripts/reference.py" read styles
```

`reference.py` resolves captured machine paths into this installed package when
reading text. Source snapshots remain byte-for-byte attributable; historical
runtime paths are evidence, not executable setup. Use the portable helpers here
or adapt a selected source after checking its dependencies.

## Choose the relevant route

| Deliverable | Read next |
| --- | --- |
| Complete film | `workflow`, `styles`, `creative`, `skill:motion-video-director` |
| Real mesh 3D / voxel / Minecraft | `skill:threejs-scene-setup`, `skill:threejs-animation`, `skill:minecraft` or `skill:low-poly` |
| Blender characters or scenes | `blender`, `skill:blender-workflow`, `skill:blender-core`, `skill:blender-asset-qa`; add `skill:blender-motion-state-inspection` as needed |
| React film | `skill:remotion-create`, `skill:remotion-best-practices`, `skill:remotion-captions`, `skill:remotion-render` |
| HTML / CSS / GSAP film | `skill:hyperframes`, `skill:hyperframes-cli`, `skill:media-use` |
| 2.5D cartoon or stickman | `cartoon`, `stickman`, `skill:directing-stickman-videos` |
| Lemo or custom code film | `lemo`, selected one of the 99 pinned style guides |
| Writing / comedy / explainer / product | `creative`, `content`, selected writing skill |
| Camera / acting / scene motion | `camera`, `craft3d`, relevant animation principles |
| Narration / subtitles / soundtrack | `voice`, `skill:animator-free-media`, `skill:sound-effects` |
| UI / interactive motion | `skill:animate`, `skill:choreograph`, `skill:gestures`, `skill:animation-performance` |
| Doodles / ink / paper / paintings / pixel effects / fluid / particles | `effects`, `skill:creative-effects`, then the selected one of sixteen pinned source entrypoints |
| Reference forensics | `skill:rea-video`, `video-references`; study the full runtime |
| Math / physics / Godot / Bevy | `lab`, selected `animation-libraries`, `godot-*` or `bevy-*` skill |
| AI assets / optional cloud tools | selected `9router-*`, `scenario-*`, `fal-3d` or provider guide; verify live access and schema |
| Editable layer composition | `effectcraft`; optional host integration, with normal film verification |

The [full skill index](manifests/skills.json) includes every captured named skill,
including the additional skills absent from Nile's older catalog. The 117-entry
style catalog and the separate 99-style Lemo catalog retain overlaps; these are
source entries, not distinct certified renderers.

For Blender, read [the portable integration guide](docs/BLENDER.md) and
`reference.py read blender` before selecting methods. The
[pinned source library](references/nile/blender-integrations/README.md) surveys
40 selected repositories, bundles 37 licensed source snapshots and indexes 366
canonical methods. Its 28 default production skills and `blender-workflow` hub
preserve existing local variants. Add motion-state inspection for rigs,
contacts, retargeting and facing problems. Source capture does not activate an
MCP connection: selected bridge setup and runtime acceptance remain separate
target-host steps.

The [creative effects setup guide](docs/CREATIVE-EFFECTS.md) connects all sixteen
requested libraries to captured source, exact dependency choices, executable
technical checks and recorded runtime limits. Read it before installing or
adapting a source kit. It includes Rough.js, anidoodle, line art, Sakuga,
papercraft, Huashu, pixelfx, Fluid, Quarks, p5, Zdog, Anime.js, GSAP, Lottie,
Motion Canvas and Manim Community.

For HyperFrames commands use `scripts/hyperframes.py`, which disables usage and
account-identity telemetry in its child environment. Before running a captured
HyperFrames/media-use script directly, set both `HYPERFRAMES_NO_TELEMETRY=1` and
`DO_NOT_TRACK=1`; source snapshots preserve the upstream behavior unchanged.

## Production contract

1. Record audience, exact requested duration, language, format, style, references
   and deliverables. Preserve an explicit 60-second brief: write sufficient
   narration and action for 60 seconds at natural delivery speed. Never shorten
   the requested film to accommodate an underwritten script. Use portrait
   1080×1920 / 30 fps only when the brief leaves format open.
2. Verify changing claims, rights, asset provenance and any supplied reference.
   Study the reference across its full runtime, including camera sequences and
   measured speech pacing. Separate visual sampling, transcription and listening.
3. Preflight the chosen renderer, fonts, browser/GPU, audio tools and dependencies.
   Reuse a working installation. Installation commands are instructions for the
   requested setup, not automatic authorization for accounts, uploads, purchases,
   model downloads or publishing. Imported scripts remain untrusted references.
4. Write an original script and shot ledger together. Connect each line to
   before/action/result, acting, contact ownership, camera, environment and sound.
   Use the reference's range of framing, reveals, parallax and camera changes when
   requested; merely following a character does not satisfy an active camera brief.
5. Record final narration at the agreed natural speed, measure real samples and
   word/phrase timings, then schedule picture and captions. Remove unintended
   gaps rather than adding blanket beat delays. Change wording or staging instead
   of artificially accelerating speech. Never change the brief's language silently.
6. Prove the hardest requested look with a rendered shot and a motion preview.
   Real 3D requires actual geometry, depth and perspective. Flat drawings in lit
   3D sets are 2.5D; name the technique honestly. Check prop contacts and action
   extremes, not only attractive stills.
7. Build a deterministic seekable timeline. Captions follow the selected recording;
   highlight the latest word that actually started. Test boundaries, pauses and
   reverse seeks. For the Historical What-If opening convention only: frame zero
   is the live thumbnail, titles leave first, context labels follow, and only
   subtitles remain after 3.20 seconds. Do not apply this project rule everywhere.
8. Complete the task-appropriate soundtrack: narration/dialogue, balanced music,
   ambience and synchronized effects. Intentional silence or dry auditions are
   allowed when the brief calls for them. Use cleared cached media first, preserve
   credits, and never treat copyrighted meme recordings as free stock.
9. Verify the actual final MP4: streams, dimensions, frame count, exact requested
   length, full decode, non-silence, integrated loudness, true peak and A/V sync.
   Review final-container frames and motion, caption semantics and the soundtrack.
   Automated signal checks do not prove intelligibility or human listening.
10. Deliver unique files to the configured output directory, default
    `~/Outputs/nile-outputs/`. Verify copied hashes and append a delivery manifest.
    Keep drafts, silent intermediates and failed exports in their project. State
    unperformed listening/playback checks and provider limitations precisely.

## Portable helpers

```sh
# Create an original working project, outside this library.
python3 "$NILE_SKILL/scripts/new_project.py" /absolute/work/my-film --engine threejs
# Inspect final media; add the brief's actual acceptance limits.
python3 "$NILE_SKILL/scripts/verify_media.py" /absolute/work/my-film/out/final.mp4 \
  --width 1080 --height 1920 --fps 30 --duration 60 --require-audio
# Validate the package itself, without installing or downloading anything.
python3 "$NILE_SKILL/scripts/verify_package.py"
```

See [examples and templates](docs/EXAMPLES.md), [audio and captions](docs/AUDIO.md),
[capability evidence](docs/CAPABILITIES.md), [package inventory](docs/CONTENTS.md)
and [rights and distribution](docs/DISTRIBUTION.md). A two-second render smoke
test proves only its small renderer path, never a finished narrated film.

## Host independence

OpenBot, EffectCraft, FilmCraft, FigCraft and provider tools are optional. Discover
their actual schemas when present. Without them, use the corresponding local
renderer, FFmpeg, files and explicit artifact paths. Do not invent tool names,
share the original host's accounts or assume a saved login exists elsewhere.
Use the target host's secure credential mechanism only when needed by the brief.
The original private chat archive, credentials, environments, model weights and
process state are not part of this skill.
