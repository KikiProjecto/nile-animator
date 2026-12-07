# Rickstyle — bundled and executable

Read the mandatory [graphics quality contract](../GRAPHICS_QUALITY.md) before animation
planning, production, delegation or review. Require individual per-asset shadows,
grounded contacts, detailed graphics and expressive motion with bound per-shot
still/motion evidence; unchecked required evidence blocks final acceptance.

Use this route for Rickstyle / GrabityMan V5: actual mesh-based Blender 3D,
rounded white heads, capsule torsos, curved limbs, expressive face textures,
PBR rooms, ink outlines and restrained practical-light glow. This is a starter
and method library, not an existing creator's footage or a finished film.

## Read and run

Resolve the installed Nile folder as `NILE_SKILL`. Install Nile once through
[the npx route](INSTALL.md); these commands do not fetch another source pack.

```sh
python3 -B "$NILE_SKILL/scripts/reference.py" read rickstyle
python3 -B "$NILE_SKILL/scripts/reference.py" read rickstyle-mode
python3 -B "$NILE_SKILL/scripts/reference.py" read rickstyle-camera
python3 -B "$NILE_SKILL/scripts/rickstyle.py" check
python3 -B "$NILE_SKILL/scripts/rickstyle.py" scaffold /path/to/new-shot --format 9:16
python3 -B "$NILE_SKILL/scripts/rickstyle.py" preview /path/to/new-shot --frames 1,15,30,60,120,180
```

Use a fresh project folder outside the installed skill. Scaffolding refuses an
existing folder. Use `--format 16:9` for landscape, or even `--width` and
`--height` values for a small proof. The starter runs at 30 fps; `--seconds`
sets a whole-frame duration of at least 1 second. Adjust sampled frames for
a shorter timeline. Pass `--blender /path/to/blender` to check/preview if needed.

Prerequisites are a local Blender executable and a Python environment with
Pillow. FFmpeg is required later for film encoding. The helper installs nothing,
starts no service and contacts no provider. It executes the project's Python
only when `preview` is explicitly requested; review changed project scripts first.

Preview generates procedural textures in the project, packs used images into
an editable generated `.blend`, renders selected PNGs, and creates a unique
`.gm_logs/lookdev/run-*/` folder containing the scene, contact sheet, render log
and `scene-facts.json`. `evidence/preview.json` points to the latest run. Each
run preserves earlier scenes and avoids filesystem timestamp assumptions.
It records missing-resource and sampled forward/reverse
object-transform checks. Existing textures are reused; a changed generator or
missing texture requires review instead of overwriting custom work automatically.

## Included resources and integration

- `resources/rickstyle/SOURCES.json`: exact public revision, file hashes and MIT
  attribution. Captured upstream files remain unmodified.
- `resources/rickstyle/upstream/`: V5 mode, camera playbook, source skill,
  kit, generator, scene template and original render wrapper with its licence.
- `templates/rickstyle/`: Nile's executable adaptation and compatibility helper.
- `resources/rickstyle/RUNTIME.json`: adapted file hashes and change record.
- `scripts/rickstyle.py`: supported source check, safe scaffold and proof render.

The upstream render wrapper is preserved for reference, not exposed as Nile's
runtime. It depends on additional upstream preflight/audio/QA modules and assumes
older Blender APIs. Use Nile's wrapper above; do not substitute an undocumented
`render_rickstyle.py` command or run upstream setup/download scripts.

The adaptation handles EEVEE naming, layered animation actions and newer
compositor node groups/sockets. It retains real outlines and effects; the proof
uses CPU compositing for portability. Upstream absolute guarantees, render-speed
figures, retention claims, prescribed voices and missing reference video
assertions are source claims, not Nile acceptance results.

## Checked readiness and limits

The local Blender 5.3 proof rendered six portrait samples at 360 × 640, using
49 mesh objects, 4 curve objects, 5,485 mesh vertices and 27 actions. Used image
resources were packed with none missing. Sampled forward/reverse object matrices
matched. The rendered contact sheet was visually inspected.

These checks establish the bundled starter path on this host. They do not
certify every kit helper, Blender 4.5 or every device/GPU. Run the same small
proof on the target computer. Continuous motion and fresh installed-copy results
are recorded in the external delivery report when performed; this guide does
not turn unperformed tests into passed checks.

## From proof to finished film

Customize an original script, props and action; keep the chosen style and exact
user duration. Measure normal-speed narration and real word timings before
scheduling cuts, acting, captions and contact sounds. Follow the
[production contract](OPERATING.md), [audio guidance](AUDIO.md) and relevant
Blender QA methods. The starter's six seconds of walking are technical proof
content; do not loop or stretch them to fill a story.

After preview approval, the explicit Blender animation path is:

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python /path/to/new-shot/scene_rickstyle.py
```

Render from local resources. Encode the actual rendered frame range with the
measured audio master and captions, then verify the final MP4's full decode,
duration, streams, synchronization, loudness and true peak. Review actual motion
and disclose unavailable listening. A silent proof is not a delivered film.
