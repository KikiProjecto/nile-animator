# Animator skill validation

The collection and production workflow are available. Complete automatic discovery in the installed OpenBot build is limited; it is not equivalent to the filesystem inventory.

## Creative direction and local voice integration — December 2, 2026

- Current refreshed catalog: **405 named entries / 398 distinct sources**. Counts in older sections below describe those dated imports.
- Registered and installed `nile-creative-direction` revision 1: original cross-department direction, 20 content modes, 32 camera/mechanics/treatment entries, 3D craft, voice production and practical evaluation exercises. [Guide](creative-direction/README.md), [requested resource routes](creative-direction/resource-map.md), [source registry](creative-direction/sources.json).
- Reused existing stickman, CloudAI specialist/pointer routes, Artem, HyperFrames, Lemo and other installed sources. Added five pinned documentation-only reference packs for Emalorenzo, Impertio, Freshtechbro, Maverick and Moh's cinematic method; linked two already stored copywriting sources. No renderer upgrades or duplicate installations of existing packages.
- Source integrity checks cover 200 snapshot documents; selected study covered 41 snapshot files, 43 local source records and 22 Kokoro source/mechanism files. Not all snapshot content, gallery clips or examples were studied or executed. New WebGPU/R3F/physics/Skia runtime paths remain untested.
- Installed isolated CPU Kokoro-FastAPI with checked model/source hashes and manual loopback service. Stock speech, weighted blending, captioned output, retained-take decoding/timing and lifecycle checks passed. [Voice workflow](KOKORO_VOICE_WORKFLOW.md) distinguishes mechanism, tested features and limits.
- Nile's project narration adapter additionally passed strict canonical-WAV decoding, sample-for-sample preservation of the streamed PCM, request-cache reuse without a new TTS call, cue offsets and invalid-timing rejection. [Evidence](.openbot-memory/creative-direction-20261202/adapter-v2-smoke/verification.json).
- [Integration checks](.openbot-memory/creative-direction-20261202/integration-checks.json) passed source/catalog hashes, 16 requested-resource routes, 80 local links and preservation of the original nine production-stage headings. Compilation checks passed for the changed Python tools. Corrected only the Lemo wrapper's obsolete output folder and separate-voice-route wording; pinned upstream files retained.
- Existing final films were not rebuilt. Human listening, reference tuning, multilingual/long-load acceptance and universal creative mastery are not established. Tuning is disabled and no personal reference was used. The OpenBot discovery limitation below remains a known historical host limitation; the complete file catalog and explicit workflow routes are available.

## Lemo-Opuscar integration — November 28, 2026

- Pinned upstream skill package and Nile wrapper installed; workflow and style-selection routing updated. Current catalog: **396 named entries / 389 distinct sources**; earlier counts below describe dated imports.
- All **99 styles in 15 categories** are present and source-hash verified. [Setup guide](LEMO_OPUSCAR.md), [style index](tools/lemo-opuscar/STYLE_CATALOG.md), [verification](tools/lemo-opuscar/verification.json).
- Isolated Node/Python core installed; npm audit reported zero vulnerabilities. Existing system tools and headless browser reused. No browser, voice-model or sample-pack downloads. Upstream tracked files unchanged. Toolkit-only POSIX `od` link fixes a host command-name collision without global configuration edits.
- Original technical test: moving Three.js mesh plus synthesized music/SFX; 640×360, 24 fps, 48 frames, 2.000 seconds, matched video/audio duration. Strict full decode, visual final-frame review and audio measurement passed: **−14.0 LUFS / −4.0 dBTP**. No narration by design; independent listening not performed. Test remains outside the production Final folder.
- Optional voice/models, sample libraries and style-specific tools remain subject to production preflight. This is not certification of 99 complete style renders. Local routing avoids automatic setup/update/download/publish commands, and retains licence and asset exclusions.
- Repeat installation check: `python3 tools/lemo-opuscar/verify_install.py`.

## Verified collection

- The animator catalog now contains **387 named entries resolving to 380 distinct skill sources**.
- The workspace has **395 skill entrypoints** in `.agents/skills`, including supporting skills outside the animator catalog.
- All 387 catalog files resolve, parse as YAML, contain names and descriptions, and match their catalog hashes.
- Imported the pinned animation/video reference collection: **107 source entrypoints across 15 available repositories**. Thirty-one were already installed byte-for-byte; 76 new source-linked wrappers were added under `motion-ref-*` without overwriting existing skills.
- Every wrapper points to its pinned source directory and records the original SHA-256. Three invalid upstream headers remain unchanged in the source snapshot; wrappers expose valid local metadata.
- Re-import is idempotent and refuses changed source hashes or occupied paths. Manifest: [animation-skill-imports.json](animation-skill-imports.json); installer: [import_animation_references.py](scripts/import_animation_references.py).
- `Miftahul-Islam-Efaz/Motion-graphics-skill` remains unavailable and supplied no entrypoints to import.
- Ten legacy `xingchi-*` names differ from their source's declared skill name. Seven are aliases of another catalog entry; the other three expose sources named `3d-games`, `game-art`, and `game-audio`. These aliases remain readable by path; they are not evidence of matching native skill registration.
- The refresh command completes with **zero new links**. Global sources and existing local variants remain in place.

## Repairs and routing

- Corrected `animation-principles` to declare the same name as its folder.
- Corrected `low-poly`'s YAML description using a folded string. The unquoted colon in its original description was invalid YAML.
- Both repaired entrypoints pass the installed skill validator. Their Markdown instruction bodies are unchanged. Original files and hashes are backed up in `.openbot-memory/skill-metadata-backups/2026-11-25/`.
- Changed the real-3D workflow's starting point from the generic `threejs` upstream pointer to the full installed `threejs-scene-setup` instructions. Specialist animation, lighting, loading and material skills are present.

## OpenBot discovery limit

Jason's check returned **197 skills, all enabled**. A direct read reproduced the incomplete list and confirmed the two original metadata problems; a read after the repairs no longer reported those two problems.

Inspection of the installed application explains the count: `MAX_SKILLS_PER_FOLDER = 200`; candidate names are sorted and sliced before three OpenBot-owned entries are excluded. In this workspace, the cutoff is `scenario-patina-retexture`. Later folders such as `scenario-ugc` and `threejs` exist but fall outside this app scan.

A two-link test in the supported alternate `.claude/skills` root made the missing test entries appear in the app, but both carried the warning: `Codex CLI does not read .claude/skills. Copy this folder to .agents/skills.` They were already in `.agents/skills` beyond the scan cutoff. The two test links were removed. No application binaries, provider settings or permissions were changed.

For this setup, the provider's declared workspace skill root is `.agents/skills`. Native CLI discovery of every collected skill was not independently proven. Use `ANIMATOR_SKILLS.md` and read the selected source entrypoints directly; `AGENTS.md` already instructs animation tasks to follow that workflow.

## Remaining limits

- Native OpenBot discovery still caps candidates at 200 per folder; the full 387-entry inventory is available through [ANIMATOR_SKILLS.md](ANIMATOR_SKILLS.md) and direct workspace paths, but automatic discovery of every entry is not established.
- Imported wrappers are reference guidance, not proof that renderers/providers work. Upstream scripts, paid/cloud calls, credential use, uploads and publishing were not run.
- No renderer readiness tests or video renders were performed during this skill import.
- The previously completed GTA VI MP4 was not edited.
- OpenBot rejected the feedback-card request from this resumed exchange. **No public issue was sent.**
- A temporary diagnostic copy of the installed app source was created at `/tmp/openbot-codex-source.js` for read-only inspection.
