# Stickman What-If Studio

This complete local reference preserves the six supplied ZIP files and all
sixteen fenced kit/example files from the guide. The technique is flat 2D
characters in real 3D sets (2.5D); it does not satisfy a request for mesh-based
3D characters by itself. No film or runtime certification accompanies inclusion.

## Inspect or start a project

Resolve `NILE_SKILL` to this installed folder:

```sh
python3 -B "$NILE_SKILL/scripts/reference.py" read stickman-whatif
python3 -B "$NILE_SKILL/scripts/stickman_whatif.py" verify
python3 -B "$NILE_SKILL/scripts/stickman_whatif.py" doctor
python3 -B "$NILE_SKILL/scripts/stickman_whatif.py" scaffold /absolute/work/new-film
python3 -B "$NILE_SKILL/scripts/stickman_whatif.py" doctor /absolute/work/new-film
```

The native CLI exposes `nile-animator whatif` for this route and
`nile-animator stickman-whatif verify|scaffold|doctor` for the helper.
Successful helper results are JSON; invalid arguments or files return exit 2
with a diagnostic on stderr. Verify checks inventories, exact source hashes,
guide fences and the embedded-file bindings. Doctor only inspects metadata and
PATH entries for Blender/FFmpeg/ffprobe; it does not execute version probes,
import upstream Python, check models or claim renderer readiness.

Scaffold creates a fresh external working directory. All originals go under
`originals/`; the exact derived `kit/` and `examples/` directories are editable
working files. Inventories and a provenance marker are retained. The source guide
stays `originals/stickman_guide.md`; it is never activated as `CLAUDE.md` or
`AGENTS.md`. No setup, dependencies, venv, Blender, models, speech or render is run.
Each project also carries the exact `GRAPHICS_QUALITY.md` contract and a
`quality-review.md` record initialized to `not checked`. Its README links the
contract; record per-shot asset/shadow/contact/material/motion evidence before
acceptance. Missing or changed contract bytes prevent scaffolding/publication.

Publication of the complete private staging directory uses held no-follow
directory handles and Linux `renameat2(RENAME_NOREPLACE)`, an atomic operation
that refuses an existing target. Concurrent destination, parent or staging name
replacement cannot redirect child writes into an existing project. Unsupported
hosts refuse scaffolding before creating its parent. Failed private staging
copies may remain as `.nile-shorts-*` for inspection; no potentially replaced
user directory is deleted. This assumes a trusted local parent; it is not an
isolation boundary against an arbitrary hostile process with the same user ID.

## Complete source inventory

| Resource | Content |
| --- | --- |
| `resources/stickman-whatif-studio/source/` | All six originals: guide, README, PROOF, LICENSE and standalone rater files |
| `resources/stickman-whatif-studio/embedded/kit/` | Exact studio, characters, voice, setup, render, finish, check and rater bodies |
| `resources/stickman-whatif-studio/embedded/examples/` | Complete smoke and bridge scripts, casts, scenes and sources |
| `manifest.json`, `embedded-manifest.json` | Source ZIP identity, 22 file hashes, bytes and guide line bindings |
| [Source notice](../resources/stickman-whatif-studio/NOTICE.md) | Supplied provenance and original MIT copyright/permission notice |

`source/rater/rate_prep.py` and `embedded/kit/rater/rate_prep.py` differ; both
are preserved. The package seal and builder retain this complete inventory on
refresh. Prior Rickstyle and Animated Shorts resources remain separate.

## Production rules and known limits

Current user instructions and [Nile's production contract](../SKILL.md) govern
every imported default. Keep the requested duration and language, normal natural
voice, measured captions, appropriate full soundtrack, proof shots and checks
of the actual final file. Do not impose the guide's 55–66 seconds, 200–225 WPM,
automatic speech acceleration/regeneration, always-moving camera, no-SFX rule or
optional-only music when these conflict with the brief. Source inclusion and
automated checks do not approve an incomplete film.

Read the mandatory [graphics quality contract](../GRAPHICS_QUALITY.md) before
production: each physical cut-out/prop needs its own appropriate shadow/contact
and intentional animation state, backed by per-shot still and motion evidence.
The preserved upstream examples do not establish that these requirements pass.

Review source behavior before any separately authorized execution:

- `kit/setup.py` installs Python dependencies and downloads Blender, voice/timing
  models and a font. The helper never invokes it.
- `kit/voice.py` regenerates recordings and applies an uncapped speed factor;
  preserve normal measured speech instead. Importing some source modules also
  performs work, so the helper does not import them.
- Source `PROOF.md` records a single-frame clipping flash at 7.53s, cast14 beard
  problems and the uncapped voice bug. Its historical render/performance claims
  are unverified here, and its blind rating was not run.
- `gate/make_gate.py` is referenced by the proof but absent from both inventories.
  It is not reconstructed. Complete supplied source does not imply this missing
  upstream checker exists.
- Resume rendering skips existing frames. Use a fresh output directory and
  verify final-container transitions; stale frames and historical example claims
  do not prove a new scene works.

Static review also identifies these unadapted upstream boundaries. The inert
helper does not expose an execution command; a later authorized runtime must
address the relevant failures and test its adaptations separately.

| Source behavior | Required runtime protection or review |
| --- | --- |
| Cast/group names become output paths; group counts are unbounded | Validate single-component IDs and budgets; use a fresh trusted output tree and reject links |
| Resume skips old frames; finish sorts existing JPEGs and derives duration from count | Bind output to current inputs; require contiguous expected frames and both audio/video duration bounds |
| Windows voice fallback interpolates paths into PowerShell source | Use bound data parameters before permitting that path |
| Check decimates 30 fps output to 15 fps; long cut gaps are notes; caption/voice checks trust sidecars | Review every final frame and bind captions/audio evidence to the actual encoded movie |
| Both raters ignore extraction exit codes and can reuse stale images | Build a fresh checked evidence packet tied to the final movie hash |
| Stillness/silence summaries omit information needed by the scoring thresholds | Retain measured intervals and honest visual/listening coverage; a score is not certification |
| Media subprocesses collect unbounded output without deadlines | Enforce duration, output-byte/file and time budgets with child cleanup before runtime use |

The supplied lineup shows only the first fourteen characters; camera gaps are
warnings and character baking uses initial-position proximity. Inspect action
extremes and movement bounds rather than accepting these heuristics as proof.

Do not install, download, upload or publish merely because a reference says to.
The supplied [MIT license](../resources/stickman-whatif-studio/source/LICENSE)
is retained verbatim. Its presence does not approve publication or establish
rights to unrelated media and assets.
