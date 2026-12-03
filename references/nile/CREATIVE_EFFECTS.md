# Creative animation and effects library

Read this for the sixteen requested animation libraries. All source revisions,
entrypoints, licences and readiness notes are in
[the registry](creative-effects/registry.json). Code and documentation snapshots
live in `creative-effects/sources/`; their `SNAPSHOT.json` records source file
hashes, excluded downloads/media and the exact commit. Checked December 3, 2026.
This is a dated setup, not a promise that a future `latest` release is compatible.

Use this library with [Nile's production workflow](ANIMATOR_WORKFLOW.md),
[creative direction](creative-direction/README.md) and the existing
[style catalog](ANIMATION_STYLES.md). Record the selected technique in the project.
The new libraries supplement the 117-entry catalog and the separate 99-style
Lemo catalog; overlapping style lists are not added together.

## Choose one route

| Requested tool | Bundled source entrypoint | Use and acceptance check |
| --- | --- | --- |
| Rough.js | [README](creative-effects/sources/rough-stuff--rough/README.md) | Seeded rough Canvas/SVG paths; animate reveal/transform separately and check repeatable seeds |
| anidoodle | [Skill](creative-effects/sources/alexgreensh--anidoodle/skills/anidoodle/SKILL.md) | Drawing films, doodle loops and 32 source styles; preserve its film metadata and test draw-on order, loop seam and determinism |
| line-art-animation | [Skill](creative-effects/sources/JDhruv14--line-art-animation/skills/line-art-animation/SKILL.md) | SVG ink actors and TypeScript motion; test poses, contact, stroke travel and DOM lifecycle |
| Sakuga VFX | [Skill](creative-effects/sources/finktheartist--sakuga-vfx/skills/sakuga-vfx/SKILL.md) | Browser ink bursts, puffs, slashes and animated controls; use the paused/manual clock for capture and review impact timing |
| papercraft | [Skill](creative-effects/sources/xikhar--papercraft/skills/papercraft/SKILL.md) | Printed cards, hinges, thickness, macro framing and shadows; distinguish 2D cutouts from actual mesh geometry |
| huashu-art-motion | [Skill](creative-effects/sources/alchaincyf--huashu-art-motion/SKILL.md) | Paintings with internal movement and explainer grammars; read the relevant Chinese reference body through the agent, keep one coherent style and use original characters |
| pixelfx | [Skill](creative-effects/sources/patch-gg--pixelfx/skills/pixelfx/SKILL.md) | 244 effect modules, frame buffers and sprite sheets; choose a small set, retain crisp scaling and verify seeded reset/replay |
| WebGL Fluid | [README](creative-effects/sources/PavelDoGreat--WebGL-Fluid-Simulation/README.md) | Interactive GPU smoke/liquid ink; adapt the demonstration's wall clock, random inputs, promo links and telemetry before embedding or deterministic film capture |
| three.quarks | [README](creative-effects/sources/Alchemist0823--three.quarks/README.md) | Three.js mesh particles, emitters and behaviours; fixed simulation steps, seeded randomness and reset/replay are separate from rendering |
| p5.js | [README](creative-effects/sources/processing--p5.js/README.md) | Canvas creative coding; wait for the first draw before seeking and control random/noise seeds |
| Zdog | [README](creative-effects/sources/metafizzy--zdog/README.md) | Rounded pseudo-3D illustrations with Canvas/SVG; describe them as illustration rather than mesh-rendered 3D |
| Anime.js | [README](creative-effects/sources/juliangarnier--anime/README.md) | Object/DOM/SVG animation; use the selected version's named imports and paused timeline seeking |
| GSAP | [README](creative-effects/sources/greensock--GSAP/README.md) | DOM/SVG/Canvas property motion and HyperFrames timelines; pause, seek in seconds, and test reverse seeks |
| Lottie | [README](creative-effects/sources/airbnb--lottie-web/README.md) | Play supported animation JSON using SVG/Canvas; wait for loading, use frame seeking and verify unsupported effects/assets |
| Motion Canvas | [README](creative-effects/sources/motion-canvas--motion-canvas/README.md) | Generator-based editable 2D scenes; source/API modules exist, runner compatibility still needs review |
| Manim Community | [README](creative-effects/sources/ManimCommunity--manim/README.md) | Mathematical scenes with original exposition; Python Manim Community, with separate TeX setup for TeX objects |

Huashu's current README says 36 styles while several image captions retain 35.
Treat these as source descriptions; neither count certifies rendered readiness.
Sakuga's control heading and listed controls also differ; use actual source APIs.

## Installation and isolated projects

Reuse the host's working Node, Python, FFmpeg and browser. The portable package's
`docs/INSTALL.md` covers Linux, macOS and Windows prerequisites and CLI activation.
Keep each project outside the skill/source library. Preserve existing projects.
Installing the libraries does not authorize stock/model downloads or publishing.

The checked JavaScript environment has exact dependencies in
[package.json](creative-effects/runtime/package.json) and
[package-lock.json](creative-effects/runtime/package-lock.json). Set `NILE_ROOT`
to this workspace, or to `references/nile` inside the installed portable skill.
In an empty project directory:

```sh
cp "$NILE_ROOT/creative-effects/runtime/package.json" ./package.json
cp "$NILE_ROOT/creative-effects/runtime/package-lock.json" ./package-lock.json
npm ci --ignore-scripts
npm audit
```

This installs the combined optional toolbox. Prefer only the selected dependencies
when building a smaller project:

```sh
npm install --save-exact --ignore-scripts roughjs@4.6.6
npm install --save-exact --ignore-scripts p5@2.4.0 zdog@1.1.3
npm install --save-exact --ignore-scripts animejs@5.0.0 gsap@3.15.1 lottie-web@5.13.0
npm install --save-exact --ignore-scripts three@0.187.0 three.quarks@0.18.0
```

Anime.js 5 uses `import {animate} from 'animejs'`. The checked GSAP import is
`import {gsap} from 'gsap'`. Quarks 0.18.0 declares Three >=0.182.0; do not inject
it into an older pinned renderer. Anidoodle includes its own older Three version:
keep that engine isolated. p5's default module bundle failed in the local esbuild
test; its prebundled `node_modules/p5/lib/p5.min.js` is the checked browser route.
p5's default translation loader can request its CDN; audit/localize that loader
before claiming a fully offline project.

### Source kits, without npm name confusion

There is no need to guess package names for anidoodle, Sakuga, papercraft, Huashu
or pixelfx. Use the bundled, pinned source directories. In particular, the npm
packages named `papercraft` and `manim` are not these requested repositories.

- anidoodle: read the skill and `engine/package.json`; its scaffold command is
  `node "$NILE_ROOT/creative-effects/sources/alexgreensh--anidoodle/skills/anidoodle/engine/tools/scaffold.mjs" /absolute/new/project --film intro --format 9x16 --duration 12`.
  Review the generated manifest, install dependencies in that project and reuse
  an existing compatible browser. Read its browser adapter before capture;
  do not blindly run its Chromium or large audio-download examples.
- Line art: copy the pinned source into a new project. Its declared commands are
  `npm install --ignore-scripts`, `npm run typecheck`, `npm run build` and `npm run dev`.
  Review the lock/dependency audit before executing the selected runner.
- Sakuga: copy the needed plain JS component or `skills/sakuga-vfx/core.js` and
  its notices into the project. No npm runtime is required. Pause with
  `SakugaFX.paused = true`, then step `SakugaFX.advance(1 / fps)` after cueing effects.
- Papercraft: read its `references/engines.md`, `three-js.md`, `motion.md` and
  `mechanisms.md`; select its browser kit. Optional analysis/capture scripts need
  an isolated Python environment with `python -m pip install numpy Pillow playwright`.
  Reuse the existing browser; FFmpeg is separate. Do not run capture before
  checking its actual `--help`, browser path and output behaviour.
- Huashu: read the selected `references/` chapter and `scripts/capabilities.py`.
  Adapt the chosen browser/Python engine in a new project. Its source scripts
  have different optional dependencies; do not install every provider or run
  its delivery/upload helpers. Use Nile's measured narration and final checks.
- pixelfx: copy `src/core` and selected `src/fx` modules, preserving relative
  imports and notices. No runtime dependency is needed for those modules.
  Its optional tools use esbuild. Run `node tools/render.mjs ice/frost-nova --sheet`
  inside a prepared source copy to export a sprite sheet; review tool dependencies
  and browser selection before doing so. Replace the reserved gallery font.
- Fluid: serve a new local copy with `python3 -m http.server 8000 --bind 127.0.0.1`.
  Use the simulation code, not the upstream promotion/analytics page as a product
  template. WebGL extensions, GPU fallback and repeatable export remain per-project checks.

### Motion Canvas and Manim

The local Motion Canvas core/2D modules are present. Vite plugin 3.17.2 declares
Vite 4.x/5.x peers; its runner was deliberately not installed. Recheck the
compatible maintained dependency set before scaffolding:

```sh
npm view @motion-canvas/vite-plugin version peerDependencies engines
npm view @motion-canvas/core version engines
npm init @motion-canvas@latest
```

The last command is an optional setup step after dependency review. Do not force
an incompatible Vite version or treat API imports as a successful film export.
Use a verified existing renderer while this route remains limited.

Manim Community 0.22.1 already passed a short MP4 smoke in the isolated Nile lab.
For a new machine, install the platform's Cairo/Pango/FFmpeg prerequisites first
(portable `docs/INSTALL.md` has commands), then:

```sh
python3 -m venv .venv-manim
.venv-manim/bin/python -m pip install 'manim==0.22.1'
.venv-manim/bin/python -m manim --version
.venv-manim/bin/python -m manim -ql original_scene.py OriginalScene
```

On Windows use `.venv-manim\Scripts\python.exe`. LaTeX is separately installed
only for scenes using TeX; the existing smoke did not verify it.

## Runtime evidence and production acceptance

The original [Node API check](creative-effects/runtime/check.mjs) checks seeded
Rough geometry, Anime/GSAP reverse seeks, Zdog graph updates, Quarks fixed steps,
all 244 pixelfx effect imports and seeded pixel motion. Run from the captured
runtime after its project-local dependencies are installed: `node check.mjs`.
It expects sibling `../sources`; preserve that layout in an isolated test copy.

The [browser test source](creative-effects/runtime/browser-check.js) checks
original p5/Lottie drawings, a Sakuga burst and Quarks WebGL. Bundle in the runtime
with `npx --no-install esbuild browser-check.js --bundle --format=iife --outfile=browser-check.bundle.js`,
serve `creative-effects` locally and open `runtime/browser-check.html`. Run
`await window.runChecks()` in a browser evaluation. This is a technical test,
not a finished film or a blanket visual approval of every library.

Read [the checked readiness record](creative-effects/readiness.json) before
claiming a route works. For a production film, still require an original proof,
fixed/reversible timing, camera/contact checks, complete requested soundtrack,
measured captions and final-container verification. Assets, fonts, art styles,
animation engine installation and successful exports are separate facts.

## Rights and portable exclusions

Source licences remain with each snapshot. Most are MIT; anidoodle is Apache-2.0,
p5 is LGPL-2.1, Zdog carries inline MIT notices and GSAP uses its own Standard
No Charge terms. GSAP's licence is linked in its package metadata and at
https://gsap.com/standard-license/ ; it is not replaced with an MIT label.
Review the applicable terms for the intended product and preserve notices.

Huashu demo-character assets and the reserved pixelfx gallery font are retained
in the live reference capture for study, but excluded from the portable payload;
their paths/hashes and reasons remain inventoried. Original characters and
cleared fonts replace them. Generated films, downloaded demo video/audio, model
weights, installed dependencies and private configuration are also excluded.
The complete guidance/source capture does not grant blanket redistribution rights.
