# Operating the complete Nile library

The entrypoint is one discoverable skill. The nested library deliberately remains
reference material so a CLI does not have to discover hundreds of global skills
or load them all into the model context. Python 3.10+ is needed by the portable
helpers. No Python third-party package is required for discovery, staging,
installation, caption validation or media verification; FFmpeg is a separate
executable for media work.

## Path rules and precedence

1. The current brief, host permissions and user choices govern the work.
2. `SKILL.md` and these portable guides govern the packaged workflow.
3. Nile's captured production and creative guides supply detailed direction.
4. A selected source skill, style recipe or upstream example supplies methods.

Historical sources retain original absolute paths, machine identity, status dates
and project-specific conventions for provenance. They do not imply access to
that machine. Load them through `scripts/reference.py read` to replace known
source paths with this installation's actual paths. Use `reference.py path` to
locate a reference, and `manifests/origin-map.json` to audit the mapping.
The original agent instruction files are retained as
`references/nile/NILE_AGENT_INSTRUCTIONS.md` and
`references/nile/NILE_CLAUDE_INSTRUCTIONS.md`, explicitly named as reference data
so they do not enroll another CLI in the original host's continuity/account rules.

Some upstream examples refer to unshipped demo media or optional installed
software. `manifests/external-files.json` states exact destinations, source
locations, sizes, reasons and media hashes where available. Resolve those inputs
before running a selected example. A source file being present is not a runnable
dependency graph; choose the root portable starter or adapt the source with the
actual local runtime. Never run every source script as an installation procedure.

## Start a project

Use an isolated working directory and retain the requested film length. An exact
60-second request requires 60 seconds of original script/action at natural pace;
do not solve sparse narration by making a shorter film or accelerating a take.
Plan sufficient writing, record a representative audition, measure words and
samples, then revise the text and staging to fit. The previous captured short
batch is a case study, not permission to shorten a future brief.

Write `project.json` and the shot ledger before building. Include:

- audience, factual sources, intended takeaway and content mode;
- exact duration/fps/resolution/language and output types;
- palette, typography, shape/material rules and true rendering technique;
- actor objective, before/action/result, body-relative prop contact ownership;
- camera entry, movement, landing, visual reveal and environment activity;
- measured narration/timing source, caption grouping, physical sound triggers;
- asset licence/provenance/Content ID status and review acceptance evidence.

For reference-led work, sample across the full runtime and inspect the opening,
repeated shot grammar and camera changes at finer intervals. Transcribe and
measure speech separately. A contact sheet is visual sampling, not continuous
playback or human listening. Borrow methods, not another creator's story,
characters, footage, exact shot sequence or unverified factual claims.

## Renderer selection

Use a coherent engine suited to the requested look. Three.js, Blender and
mesh-based game engines can support actual volumetric 3D; cards or flat character
layers in a 3D set are 2.5D. Remotion and HyperFrames can compose rich 2D and
embedded 3D, but an engine name does not prove scene depth. EffectCraft is an
optional editable composition helper. Its camera controls alone are not proof
of mesh character or voxel rendering.

The bundled original Three.js and Blender starters are small technical scenes.
The other engines' full captured guides and source examples are in the library.
Use `reference.py search` and the installation guide, then test the actual route.
Do not introduce multiple renderers merely to demonstrate the size of the skillset.

## Review and finish

Require a proof shot of the hardest style/action, native-format framing, a real
motion preview, contact checks and deterministic seeks before a full render.
Inspect every scene and important transition. Check word highlights at onsets,
phrase holds during pauses and reverse seeks. Keep text clear of faces and props.
Only apply the historical opening-overlay policy to a project that requests it.

Export H.264/AAC MP4 with fast-start metadata unless the brief specifies another
format. Verify the final file with `verify_media.py` using the real acceptance
limits, then inspect extracted frames and motion and review the mix. Store the
review evidence separately from automated checks. A successful decode cannot
certify pronunciation, readability, story quality, rights or user acceptance.

Put verified user-facing deliverables in the configured destination; the captured
Nile convention is `~/Outputs/nile-outputs/`. Keep unique names and append checksums
and verification status to a manifest. Preserve earlier revisions and all working
sources. Use the target host's attachment mechanism if present, otherwise provide
actual absolute paths. Never claim an attachment, render or listening check that
did not happen.

## Source refresh

`scripts/snapshot_nile.py` recreates source inventories from an explicitly supplied
Nile workspace. It is an authoring tool, not a dependency of installed production.
Run it into a new staging directory so a refresh cannot retain obsolete files.
It excludes private archives except the selected reviewed documentation snapshot,
and it does not use git or perform downloads. Preserve source licence files and
review drift before adopting updates. `scripts/seal_package.py` records the final
package file checksums after validation; do not seal a failing tree.
