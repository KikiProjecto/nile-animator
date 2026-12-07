# Animated Shorts Kit — complete local integration

Read the mandatory [graphics quality contract](../GRAPHICS_QUALITY.md) before animation
planning, production, delegation or review. Require individual per-asset shadows,
grounded contacts, detailed graphics and expressive motion with bound per-shot
still/motion evidence; unchecked required evidence blocks final acceptance.

The complete user-provided kit is retained under
[`resources/animated-shorts-kit/source/`](../resources/animated-shorts-kit/source/):
all **71 original files, 781,758 bytes**, including the original skill, eight
production guides, 20-character library, environment library, Lite and Full
character renderers, camera/staging engine, checkers, tools, example, templates,
platform launchers, package metadata and lockfile. This is source inclusion;
renderer dependencies, browsers, models and media are not installed with it.

The original ZIP SHA-256 is
`e743fd9a8c5d0126d7717a8abeb13798836972ce9fe666008098d5a3d73bb856`.
The [per-file manifest](../resources/animated-shorts-kit/manifest.json) binds every
original path, size and hash. Original files stay unchanged. The
[provenance notice](../resources/animated-shorts-kit/NOTICE.md) records that no
LICENSE or redistribution grant was supplied. This local integration does not
publish the kit or grant rights to redistribute it.

## Route and verify

Resolve `NILE_SKILL` to the installed skill folder. Commands work from another
working directory and paths may contain spaces.

```sh
python3 -B "$NILE_SKILL/scripts/reference.py" read animated-shorts
python3 -B "$NILE_SKILL/scripts/animated_shorts.py" verify --json
python3 -B "$NILE_SKILL/scripts/reference.py" read shorts-workflow
python3 -B "$NILE_SKILL/scripts/reference.py" read shorts-camera
python3 -B "$NILE_SKILL/scripts/reference.py" read shorts-light
python3 -B "$NILE_SKILL/scripts/reference.py" read shorts-characters
python3 -B "$NILE_SKILL/scripts/reference.py" read shorts-environments
```

The native launcher offers `nile-animator shorts`, `shorts list`,
`search animated-shorts`, `read shorts-code` and the `animated-shorts` helper.
Direct file paths remain available for every original engine/tool/library file.
`verify` checks the entire pinned inventory, including extra files and symlinks.
The full compact verifier also checks the inner source catalog after resealing.

## Create a fresh working project

```sh
python3 -B "$NILE_SKILL/scripts/animated_shorts.py" scaffold   "/absolute/work/My Short" --story 02_my_short --json
python3 -B "$NILE_SKILL/scripts/animated_shorts.py" doctor   "/absolute/work/My Short" --json
python3 -B "$NILE_SKILL/scripts/animated_shorts.py" check   "/absolute/work/My Short" --story 02_my_short --light lite --dry-run --json
```

Scaffolding copies all 71 files into a new external project and makes an editable
story from the original `_template`, with provenance and Nile guidance alongside.
It refuses an existing/linked destination and paths inside this installed skill.
The pinned resource remains intact. No install, renderer, upstream launcher,
network request or publishing step runs during scaffold, verify or doctor.
Scaffolding requires Linux no-follow directory handles, `/proc/self/fd` and
`renameat2` with no-replace support. It builds in a private directory held open
by descriptor, then publishes the whole project without replacing an existing
file, directory or symlink. Unsupported platforms refuse project creation.
On a failed copy or publication, private `.nile-shorts-*` staging is retained
for inspection; possible user replacements are never automatically removed.
This protects publication within a trusted local staging parent and does not
claim isolation from an arbitrary hostile process running as the same user.

Read `code/CODE_README.md` and edit the new story's `timeline.ts`, `stage.ts`,
`takes.ts`, `set.tsx`, `solids.ts` and `look.ts`. The supplied five-second example
uses placeholder word timings and no narration; a scaffold is not a finished film.
Record the requested script and actual voice timing before production. Preserve
the user's duration, language, soundtrack and intended 2D/2.5D/3D technique.

## Optional checked compatibility overlay

Nile's separate local runtime check found that the original React 18/Fiber 8
engine ships React 19 type declarations, and TypeScript 7 needs explicit Node
ambient types. The original source and lockfile remain unchanged. Nile's checked
[optional overlay](../resources/animated-shorts-kit/runtime-compat/manifest.json)
is retained separately: it pins React 18 type declarations, declares
`node`, `react`, `react-dom` types and supplies the corresponding lockfile.

Opt in explicitly when scaffolding a new project:

```sh
python3 -B "$NILE_SKILL/scripts/animated_shorts.py" scaffold   "/absolute/work/Compatible Short" --story 02_my_short --compat --json
```

Only this flag applies the three compatibility files to the working copy.
Their original bytes are preserved in `NILE-ORIGINALS/code/`; the project marker
records the overlay and backup paths. The installed 71-file source stays intact.
The overlay adds no installation step. Its manifest records Nile's example
engine typecheck and gates results; these are not a full rendered-film or
cross-platform runtime certification.

## Existing runtime and Lite / Full

`doctor` reports Node and project-local `tsx`/`three` availability. It does not
install them. Reuse an existing reviewed runtime, or arrange dependency setup as a
separate explicit task. Keep dependencies and rendered output in the working
project outside the installed skill. The original lockfile is retained; retaining
it does not certify its packages, compatibility, network endpoints or rights.

When the working project's reviewed local runtime is ready, run the actual gates:

```sh
python3 -B "$NILE_SKILL/scripts/animated_shorts.py" check   "/absolute/work/My Short" --story 02_my_short --light lite --json
```

The helper uses only the project's existing local `tsx` entrypoint and Node,
sets `VIDEO` and `REMOTION_LOOK` in the child environment, and captures real gate
stdout, stderr and exit status. It never invokes `npx`, package installation or
an upstream shell launcher. A missing runtime is reported as missing, not passed.
`--dry-run` describes the intended invocation without running it.
Explicit checks require POSIX process-group support. They stream at most 1 MiB
of combined stdout/stderr and allow 120 seconds, then terminate the process group
on overflow or timeout. Other platforms retain verify, doctor and
dry-run; actual check execution is refused. The check still executes trusted
working-project code with the caller's filesystem, network and environment
permissions; process limits do not provide a sandbox.

For an explicitly requested render, use the working project's existing local
Remotion CLI with `code/` as its working directory, `VIDEO=02_my_short`, and
`REMOTION_LOOK=lite` or `full` in its environment. `src/index.ts` registers `Video`
(1080×1920) and `Preview` (540×960), both 30 fps. The original Remotion config
selects the story and replaces `chars` with `chars_full` for Full light. On
Windows, set environment variables through the calling process or shell's own
syntax; the upstream `:full` npm scripts use POSIX assignment syntax.
Do not infer a Full render from setting an environment field during gate checks.

The upstream `stills.mjs` refers to an absent `webpack.mjs`; it is retained as
original reference, not used by this helper. Use a reviewed local Remotion CLI
for stills instead. The original launchers can exhaust their filename suffixes
and reuse an existing output path; reserve a fresh output through the reviewed
working-project route.

The upstream camera/checking limits remain in the unchanged source. Missing
required camera subjects can produce nonfinite coordinates while gates still
return success. The standalone framing checker accepts a zero step and can hang;
use the helper's deadline and the standard gate's fixed positive step. Logic
checks scan unwarped staging while rendering uses the timeline warp, and framing
samples every second real frame. Therefore a PASS can miss invalid camera
targets, timeline-warp differences or a one-frame issue. Reject missing subjects
and nonfinite camera values in a separately tested working-copy adaptation before
relying on these gates for production. Review the actual rendered timeline too.

Run actual logic/framing gates and review the whole preview, contacts, captions,
Lite/Full visuals and sound. For final media use Nile's normal
[production contract](OPERATING.md), [audio workflow](AUDIO.md) and
[media verification](VERIFICATION.md). Gate success does not establish a rendered
film, narration quality, listening, full decode or final A/V correctness.

## Instruction precedence and maintenance

Current user requirements and Nile's production contract govern every use.
The original kit's defaults for length, voice, layout, agents or publishing are
reference choices; they do not authorize setup, downloads, services, uploads,
paid calls or publication. Select them only when they fit the current request.

The maintained full source keeps this complete resource, the helper, docs and
route templates. `scripts/build_compact_distribution.py` copies and checks all
71 files before sealing a separate candidate. Never patch the pinned originals
silently; keep changes in an explicit working project or reviewed adapter.
Follow [maintenance](MAINTENANCE.md) to retain current customizations and
[distribution limits](DISTRIBUTION.md) before any future release.
