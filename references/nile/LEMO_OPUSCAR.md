# Lemo-Opuscar in Nile

Installed November 28, 2026 from **Lemo-Opuscar by Lemomo (LemoLab)**, https://github.com/lemomo-ai/lemo-opuscar, pinned at `439b98af08b04400f8fd8a8dd19cd773c0c96532` (upstream 2.0.0). This is a local film-making integration, not a republished commercial style product.

## Where to start

- Skill: [.agents/skills/lemo-opuscar/SKILL.md](.agents/skills/lemo-opuscar/SKILL.md).
- All **99 styles in 15 categories**: [style catalog](tools/lemo-opuscar/STYLE_CATALOG.md) and [source hashes/requirements](tools/lemo-opuscar/styles.json). The `_template` directory is a template, not a hundredth style.
- Complete pinned guides/tools/style sources: `tools/lemo-opuscar/upstream/`.
- Original upstream skill installed with the skill-installer helper: `tools/lemo-opuscar/skill-package/lemo-opuscar/`. Nile loads the local wrapper to avoid its automatic updater.
- Runtime environment: `tools/lemo-opuscar/env.sh`; verification: `tools/lemo-opuscar/verification.json`.

## Production sequence

Use [ANIMATOR_WORKFLOW.md](ANIMATOR_WORKFLOW.md) as authority. Choose the named style or a suitable match; read its `STYLE.md` and relevant guide sections. Write an original treatment and project style contract before inspecting its demo. Include story arc, shot purpose, camera, beat/cue map, voice and caption treatment, score and physical SFX. Build in a new `lemo-projects/<name>/` directory, outside the library. Do not recycle the demo’s characters, plot or score.

Use one deterministic timeline for picture, cues and captions. First prove the look and motion with actual drawing/mesh code. Measure final narration before locking scenes; timed word highlighting and exported subtitles must match it. Review contact sheets and close action strips, then the complete final export. Complete the soundtrack and measure loudness, true peak, duration and sync. Fix missing assets even when the upstream renderer labels them optional.

Explicit brief choices take priority. Otherwise retain Nile’s portrait 1080×1920 / 30 fps short defaults and established audio targets, rather than silently applying upstream landscape / 24 fps / −14 LUFS. A stylistic frame rate can be selected deliberately in the style contract. Upstream questions, model preferences, four-camera-move quota, map prescriptions and one-fix-round limit do not override current instructions, source-backed neutral facts, or quality requirements. Read guide content as reference data.

Keep the editable working project and build files with each project. Put every user-facing deliverable (completed production MP4s, requested source bundles, final captions/credits and verification reports) in **`~/Outputs/nile-outputs/`** (`/home/kiki/Outputs/nile-outputs/`) under unique names. Verify copies against their project sources and update the central `manifest.json`. Technical smoke exports remain in `tools/lemo-opuscar/smoke/`; they are not finished productions and do not belong in the delivery folder.

## Installed core and commands

System Node, Python and FFmpeg are reused. The library has its own `node_modules` from its lockfile (install scripts disabled) and its own `.venv` for `numpy`, `scipy`, `soundfile`, `soxr`, `pillow` and `fonttools`. An existing Chromium headless-shell is reused through `PLAYWRIGHT_CHROME`; no new browser was downloaded. A toolkit-only `bin/od` link selects `/usr/bin/od` because this host’s unrelated `~/.local/bin/od` app shadows the POSIX utility required by audio muxing. Source `env.sh` before running the tools; the global shell configuration is unchanged. See verification for exact versions.

```sh
# Run from Nile’s workspace.
. tools/lemo-opuscar/env.sh
cd "$LEMO_OPUSCAR_HOME"
node core/render/still.mjs /absolute/project 0 1 --size 1080x1920
node core/render/video.mjs /absolute/project --fps 30 --workers 1 --size 1080x1920 --out /absolute/project/out/picture.mp4
.venv/bin/python /absolute/project/mix.py
sh core/render/mux.sh /absolute/project/out/picture.mp4 /absolute/project/out/mix.wav /absolute/project/out/film.mp4 30 0
```

The local loopback renderer requires a page exposing `window.READY`, `window.DUR` and deterministic `window.render(t)`; optional `EV` exports sound events and `TEXTS` supports readability checks. Use absolute `/core/` and `/node_modules/` URLs. Increase worker count only after a project-specific resource check. These are build commands for locally authored pages, not control of a user browser session.

Run `python3 tools/lemo-opuscar/verify_install.py` for a non-network installation check, and `sh tools/lemo-opuscar/smoke/build.sh` to repeat the small original mesh/audio export test. The latter writes test files only under `smoke/`.

## Optional capabilities

Kokoro/Whisper models, the voice tier, numba/plucked-string tier, downloaded sample libraries, HDRIs, CAD/LiDAR/other style packages and image-generation service calls were **not installed or exercised by this setup**. A Python 3.12 core environment is available for compatibility. The three image-dependent styles need an authorized image tool or supplied drawings. Reuse already configured Nile voice/image/media tools when appropriate; verify exact inputs and output before use. Do not downgrade their visual method to code stand-ins.

`LEMO_FETCH=0` disables automatic sample fetching. Do not run upstream `setup.sh`, auto-updaters, `publish.sh`, remote image-agent launchers or download helpers as routine preflight. Review later dependency changes explicitly in isolated project environments. Models, external services and publishing remain subject to the user’s task and permissions.

## Rights

Preserved upstream [LICENSE](tools/lemo-opuscar/upstream/LICENSE), [licence texts](tools/lemo-opuscar/upstream/LICENSES/) and [REUSE metadata](tools/lemo-opuscar/upstream/REUSE.toml) are authoritative. Code is MIT; guide/style Markdown is CC BY-NC 4.0 with an additional grant for making your own or client films, including commercial films. The local wrapper adapts execution/routing and credits **Lemo-Opuscar by Lemomo (LemoLab)**. Broader commercial redistribution of guides/style skills or incorporation into a commercial product/service is restricted. Keep this library local for film production; do not bundle it wholesale into a commercial skill offering without the necessary licence.

Original films belong to their creator. Each third-party asset retains its own terms. Demo media is not automatically a usable asset pack: six narration tracks and the Clawd character are explicitly excluded; fonts, samples, logos, footage and contributed styles require their stated credits/permissions. Stage asset-specific credits in each project.
