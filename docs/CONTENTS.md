# Compact bundle contents

The checked package manifest and indexes are under `manifests/`.

- `SKILL.md`: portable Nile production entrypoint.
- `bin/nile-animator`: native CLI launcher; [command reference](CLI.md).
- `references/nile/.agents/skills/`: all **504 named skill entrypoint files**, supporting Markdown and small default Blender Python helpers.
- `references/nile/blender-integrations/methods/`: all **366 indexed Blender
  method entrypoint files**.
- `references/nile/`: curated Nile workflow, camera, creative, style, Blender,
  voice and effects guides.
- `references/licenses/`: preserved upstream license and notice files.
- `resources/rickstyle/`: pinned MIT source, direction guides and adaptation hashes.
- `scripts/`: compact reader, doctor, Rickstyle scaffold/preview, project starter,
  caption/media checks and telemetry-safe HyperFrames wrapper.
- `templates/`: original small Three.js/Blender starters and the adapted Rickstyle kit.
- `docs/`: install, operating, contents, Blender, media, creative-effects,
  verification and distribution guides.

The full source library is not duplicated in this package. Large upstream source
trees, optional helper code and assets, test corpora, example media, renderer binaries, environments, weights,
private state and process data are omitted. Counts describe indexed text
entrypoints, not unique techniques, installed runtimes or certified tools.
# Complete Animated Shorts Kit

The [Animated Shorts guide](ANIMATED-SHORTS.md) routes to all 71 original files
(781,758 bytes): eight production guides, 20-character/environment libraries,
Lite and Full character variants, camera/staging/render engine, gates/checkers,
tools, example, templates, platform launchers, package metadata and lockfile.
They are pinned under `resources/animated-shorts-kit/source/`, with
`manifest.json` and a user-provided provenance notice alongside. The portable
`scripts/animated_shorts.py` verifies the full inventory, scaffolds an external
project and explicitly checks an existing local runtime. It installs nothing.
