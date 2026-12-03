# Installation and runtime guide

This installs the tools required by a selected Nile production route. Installing the skill itself only copies guidance and helpers; it does not install every renderer, download models, enable accounts, or run upstream setup scripts. Start with [CLI activation](CLI-AGENTS.md), inspect the machine, then install only the route needed for the brief.

Commands below are installation instructions, not a record that they were executed. They were checked against primary documentation on **December 3, 2026**. Clean-machine Linux, macOS, and Windows installations remain untested. The bundled [manifests](../manifests/) record Nile's captured versions separately from current upstream releases. Preserve an existing project's lockfile and engine version until a deliberate upgrade has passed its proof shot and export checks.

## 1. Inspect before installing

Run these commands individually; a missing optional executable is a route choice, not a reason to install everything.

```sh
python3 --version
node --version
npm --version
ffmpeg -version
ffprobe -version
blender --version
```

Windows uses `py -3` where this guide says `python3`, unless a `python3` command is already configured. Keep project directories outside the installed skill. Use a Python environment for each incompatible stack and npm dependencies inside each project. Do not copy `node_modules`, Python environments, browser profiles, personal caches, API keys, or model weights into a distributable skill.

For HTML/Three.js rendering, first check for an existing Chrome/Chromium executable and the browser cache used by the actual renderer. A browser's presence does not prove WebGL/WebGPU support: render the representative mesh scene with that executable. System fonts, video codecs and GPU drivers are also machine dependencies.

## 2. Core tools by operating system

### Debian or Ubuntu

Use the distribution's supported packages for Python, media tooling and development headers. These commands require permission to change system packages.

```sh
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip ffmpeg blender build-essential pkg-config libcairo2-dev libpango1.0-dev libsndfile1 espeak-ng
```

Distribution Node packages can lag HyperFrames' minimum. Reuse a compatible installation or install a supported Node LTS from the [official download page](https://nodejs.org/en/download). For a machine that already has nvm:

```sh
nvm install 26
nvm use 26
node --version
npm --version
```

The Node download page listed **26.14.0 LTS** when checked. This is upstream information, not a requirement to replace an existing compatible Node installation. If nvm is missing, follow its linked installation instructions from the Node download page after reviewing the installer; do not run a remote shell script as an incidental preflight action.

### macOS

With an existing Homebrew installation:

```sh
brew install node python@3.12 ffmpeg pkg-config cairo pango libsndfile espeak-ng
brew install --cask blender
```

Use [Homebrew's official installation guide](https://docs.brew.sh/Installation) if Homebrew is absent, or use the official Node/Python/Blender installers. Do not install a second package manager solely for one optional route. New Remotion releases impose their own macOS minimum; the current getting-started documentation requires **macOS 15 or later**. Keep a compatible older project pinned rather than assuming a current release works on older macOS.

### Windows PowerShell

With Windows Package Manager available:

```powershell
winget install --exact --id OpenJS.NodeJS.LTS
winget install --exact --id Python.Python.3.12
winget install --exact --id Gyan.FFmpeg
winget install --exact --id BlenderFoundation.Blender
```

Open a new terminal after installation so PATH changes apply, then verify `node`, `npm`, `py -3.12`, `ffmpeg`, `ffprobe` and `blender`. Package identifiers and available versions can change: use `winget show --id PACKAGE --exact` before installation if resolution fails. [FFmpeg's official download page](https://ffmpeg.org/download.html) links Windows builds from Gyan and BtbN; FFmpeg itself distributes source. Windows Manim/native audio dependencies may be easier through an isolated supported environment; follow the selected project's platform guide rather than transplanting Linux apt commands into PowerShell.

### FFmpeg capabilities

The official page listed **FFmpeg 9.1** as the newest stable release branch, released November 20, 2026; maintained older branches have more recent patch dates. A package manager can install a different supported build. Check features instead of assuming the version proves encoder availability:

```sh
ffmpeg -hide_banner -encoders
ffmpeg -hide_banner -filters
ffprobe -version
```

The usual Nile delivery route needs H.264 video, AAC audio, WAV decoding, `loudnorm`, `ebur128`, `silencedetect`, frame extraction and MP4 fast-start support. `volumedetect` measures sample levels; it does not replace integrated loudness and true-peak analysis. A build without `libx264` needs an explicitly selected compatible encoder and a checked output.

## 3. Three.js and deterministic mesh animation

Use a fresh project directory. These commands pin Three.js to the npm latest value observed during this guide's check; they do not upgrade retained Nile projects.

```sh
mkdir my-three-film
cd my-three-film
npm init -y
npm install --save-exact three@0.187.0 gsap
npm install --save-dev --save-exact vite
npx vite --host 127.0.0.1
```

Create `index.html` and a module such as `main.js` before expecting a picture. Import add-ons from the same installed Three.js version, for example `three/addons/loaders/GLTFLoader.js`. Do not mix a current core module with old CDN add-ons. Keep textures, fonts, meshes and audio local for export. The [official Three.js installation guide](https://threejs.org/manual/#installation) documents npm/Vite and import maps.

For a renderer to seek safely, expose a project function such as `renderAt(seconds)` that sets all object, camera, material and caption states directly from time. Use a seeded random source, fixed physics sampling or baked simulation, finite camera moves and stable asset readiness. A page that looks correct only after continuous playback has not passed reverse-seek verification.

Capture is a separate step: Three.js creates frames, while a checked browser capture script or selected compositor creates the video. Do not assume `vite build` produces an MP4. Confirm actual mesh depth and perspective with a rendered proof shot before calling the result real 3D.

### React Three Fiber, Drei and Rapier

Choose this route for a React scene that benefits from its component/asset ecosystem. Fiber 8 pairs with React 18; Fiber 9 pairs with React 19 according to its [installation documentation](https://r3f.docs.pmnd.rs/getting-started/installation). Check current peer requirements before choosing another major.

```sh
npm install --save-exact react@19 react-dom@19 three@0.187.0 @react-three/fiber@9 @react-three/drei @react-three/rapier
npm ls react react-dom three @react-three/fiber @react-three/drei @react-three/rapier
```

Do not use `--force` or `--legacy-peer-deps` to hide an incompatible graph. Resolve the declared peer requirements. Rapier's WASM readiness and simulation state must be included in asset readiness and deterministic seeking. Verify the target browser/GPU rather than implying that installing WebGPU or physics-related packages validates those capabilities.

## 4. HyperFrames HTML-to-video

The correct npm CLI is **`hyperframes`**. The registry reported **0.10.10**, requiring **Node >=22.19.0**, on the check date. Its upstream CLI supports scaffolding, diagnosis, linting, preview and local rendering.

Use Nile's [CLI adapter](../scripts/hyperframes.py) for this route. It forces
`HYPERFRAMES_NO_TELEMETRY=1` and `DO_NOT_TRACK=1` in the child process, including
when the inherited environment enables tracking. The captured upstream media
helper can otherwise send usage and available account email/username. Keep both
variables set before invoking any captured HyperFrames/media-use script directly.
The adapter invokes the pinned npm CLI; its first use may download that package.
Run it only for an authorized setup or production operation.

```sh
python3 "$NILE_SKILL/scripts/hyperframes.py" init my-hyperframes-film
cd my-hyperframes-film
python3 "$NILE_SKILL/scripts/hyperframes.py" doctor
python3 "$NILE_SKILL/scripts/hyperframes.py" lint .
python3 "$NILE_SKILL/scripts/hyperframes.py" preview
```

After editing the composition and staging the soundtrack:

```sh
python3 "$NILE_SKILL/scripts/hyperframes.py" render --output out/film.mp4
```

For repeat production, install the same CLI locally in the project and retain its package lock:

```sh
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
npm install --save-dev --save-exact hyperframes@0.10.10
python3 "$NILE_SKILL/scripts/hyperframes.py" --help
```

Reuse an existing compatible browser with the documented `--browser-path` option or `HYPERFRAMES_BROWSER_PATH` environment variable. Example, after replacing the path with the executable actually inspected:

```sh
HYPERFRAMES_BROWSER_PATH="/absolute/path/to/chrome" python3 "$NILE_SKILL/scripts/hyperframes.py" doctor
```

In PowerShell:

```powershell
$env:HYPERFRAMES_BROWSER_PATH = 'C:\absolute\path\to\chrome.exe'
$env:HYPERFRAMES_NO_TELEMETRY = '1'
$env:DO_NOT_TRACK = '1'
py -3 "$NILE_SKILL/scripts/hyperframes.py" doctor
```

A missing browser can trigger a sizable download. Inspect `doctor` and the current CLI help before authorizing it. Do not disable browser security or sandboxing to get past a safety failure. Work within the environment's browser policy; build-only capture of an owned local page is separate from controlling a person's logged-in browser.

Nile includes captured HyperFrames guidance, but a newer CLI can have a changed contract. Use [the current CLI reference](https://hyperframes.heygen.com/packages/cli) when reconciling flags. Optional upstream skill installation is `python3 "$NILE_SKILL/scripts/hyperframes.py" skills update`; review its target because it writes agent skill directories. It is unnecessary when the bundled guidance already supplies the needed route. Cloud render, account login, share and publishing commands are separate actions and are not part of installing Nile.

## 5. Remotion React video

Current primary docs offer the following scaffold. This executes the npm initializer and installs dependencies, so run it only for an authorized new project.

```sh
npx create-video@latest --yes --blank my-remotion-film
cd my-remotion-film
npm run dev
```

The npm registry reported **Remotion 4.0.548** on the check date. For an existing compatible React project, pin the Remotion packages together:

```sh
npm install --save-exact remotion@4.0.548 @remotion/cli@4.0.548 @remotion/renderer@4.0.548
npm ls remotion @remotion/cli @remotion/renderer
npx remotion compositions src/index.ts
```

If captions, transitions, media or three-dimensional helpers require additional `@remotion/*` packages, select that same Remotion release for each. Preserve the template's compatible React, TypeScript and schema-library requirements; do not force a different Zod major because an older example used one.

After a real composition exists, substitute its actual ID:

```sh
npx remotion render src/index.ts MyComposition out/film.mp4 --codec=h264 --audio-codec=aac
```

Use the documented `--browser-executable` option when reusing an inspected browser. Browser downloads, renderer-specific binaries and Linux system libraries are separate dependencies. Current Remotion documentation requires glibc 2.35+ for its general Linux route, with a stated Amazon Linux 2023 ARM64 exception. Review [Linux dependencies](https://www.remotion.dev/docs/miscellaneous/linux-dependencies) and [license terms](https://www.remotion.dev/license) for the actual environment and use case. Successful npm installation is not evidence of a rendered frame or legal eligibility for every commercial deployment.

## 6. Browser capture without unnecessary downloads

For an owned local composition, Playwright can reuse a compatible installed Chrome channel or a supplied executable path. Installing `playwright-core` itself does not supply a browser:

```sh
npm install --save-dev --save-exact playwright-core
```

Example launch configuration inside a local renderer:

```js
import {chromium} from 'playwright-core';

const browser = await chromium.launch({
  executablePath: process.env.NILE_BROWSER_EXECUTABLE,
  headless: true,
});
```

Resolve and check `NILE_BROWSER_EXECUTABLE` before launching; do not use a personal profile directory. An arbitrary executable override can be incompatible with the installed Playwright version. Match it through an actual render and seeking test. If a compatible browser is absent and a download is approved, use an isolated project package:

```sh
npm install --save-dev --save-exact playwright
npx playwright install chromium
```

Linux can additionally need browser system libraries; review `npx playwright install-deps chromium` before allowing that system mutation. [Playwright's browser guide](https://playwright.dev/docs/browsers) explains version coupling, supported channels and platform caches. Do not install all browsers when the selected renderer only needs Chromium.

## 7. Blender and 2.5D/3D sources

Use the core platform installation above or an official [Blender download](https://www.blender.org/download/). Record the installed Blender version and render engine. An old Python example can need adjustment for the current Blender API.

```sh
blender --version
blender --background --factory-startup --python my-proof-scene.py
blender --background project.blend --render-frame 1
```

Only run a Python scene script after reading it. First make an original proof scene that exercises the actual characters, material/shadow approach and camera; then validate motion and contact before a full animation. Do not treat another creator's sample script, character model, rendered clip or music as a cleared production asset. Preserve the distinction between flat 2D, 2.5D cards in a 3D set and fully modeled 3D.

## 8. Local narration, captions and audio

### Reuse Nile's checked Kokoro route

The captured Nile setup used isolated **Kokoro-FastAPI v0.10.0** at source commit `f2a5270d2ccd9590bc87e2393c774814f23fe7a1`, Python **3.12.8**, CPU PyTorch **2.8.0+cpu**, loopback port **8880**, stock voices and request-hash take caching. The captured model SHA-256 is `496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4`. These identify Nile's checked snapshot; they do not identify the latest upstream release or validate arbitrary downloads.

Use the [captured Kokoro workflow](../references/nile/KOKORO_VOICE_WORKFLOW.md) and [runtime setup guide](../references/nile/tools/kokoro-runtime/README.md) to find the owned service controller, adapter and exact model/source fingerprints. A portable installation must reconfigure paths and produce its own service/asset manifest. Reuse a healthy loopback service before creating another. Do not start every source-tree script or assume the captured runtime is already installed on a new machine. Read the portable [audio guide](AUDIO.md) for package-specific adapters and narration provenance.

For a fresh source installation, first create a separate environment and select Python 3.12. The following installs only the manager and CPU tensor layer; it is not the complete application setup:

```sh
python3.12 -m venv .venv-kokoro
.venv-kokoro/bin/python -m pip install --upgrade pip
.venv-kokoro/bin/python -m pip install uv
.venv-kokoro/bin/python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
```

Windows equivalent environment commands:

```powershell
py -3.12 -m venv .venv-kokoro
.\.venv-kokoro\Scripts\python.exe -m pip install --upgrade pip uv
.\.venv-kokoro\Scripts\python.exe -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
```

Then obtain the exact pinned Kokoro source from its [repository](https://github.com/remsky/Kokoro-FastAPI), inspect its lockfile and platform startup instructions, and follow the snapshot's CPU dependency/model installation procedure. The application has more dependencies than PyTorch. Keep its dependency resolver in its own environment. Obtain model-download authorization, verify the expected source revision and model SHA-256, retain voice asset fingerprints, bind the service to `127.0.0.1`, and leave reference tuning and voice saving disabled unless separately requested and authorized. Never weaken a failed hash check to make startup succeed.

The upstream [Kokoro README](https://github.com/remsky/Kokoro-FastAPI#readme) describes native and container routes; choose a pinned release or digest rather than `latest` for repeatable work. A container alternative, after installing Docker and checking the release, is:

```sh
docker pull ghcr.io/remsky/kokoro-fastapi-cpu:v0.10.0
docker run --rm -p 127.0.0.1:8880:8880 ghcr.io/remsky/kokoro-fastapi-cpu:v0.10.0
```

The container tag's current availability and image digest were not tested in this packaging pass. A missing historical tag requires selecting and recording a supported release; do not silently replace it with an unpinned image. Containers can include model downloads and are not a substitute for the user's download consent.

After an owned service is running, inspect its read-only health/voice endpoints before sending text:

```sh
curl --fail http://127.0.0.1:8880/health
curl --fail http://127.0.0.1:8880/v1/audio/voices
```

Use an English stock audition only for an English brief. Nile's checked route did not establish Indonesian support or personal voice cloning. Stock voice blends are not clones. Generate a short audition at natural speed, preserve exact request/settings/audio/timestamps, then schedule animation and captions from measured speech. Do not compress narration to fit a fixed target; rewrite and re-record if necessary. Some Kokoro WAV responses use streaming size sentinels: canonicalize the container without changing PCM samples, then validate strict decoding, actual duration and all spoken-word bounds.

### Other audio routes

Human-recorded speech is an appropriate free route when supplied and authorized. An optional network-based Edge TTS environment can be installed separately:

```sh
python3 -m venv .venv-edge
.venv-edge/bin/python -m pip install edge-tts
.venv-edge/bin/edge-tts --list-voices
```

The service can change or fail; this is not an offline guarantee. Any provider voice/ASR/image/video route requires its actual credentials, model availability, terms and budget to be verified. Keep secret values in the host's approved credential store. Do not include them in this package, example commands, logs or attribution records.

For local audio processing helpers in a separate environment:

```sh
python3 -m venv .venv-audio
.venv-audio/bin/python -m pip install numpy scipy soundfile soxr pillow fonttools
```

Use local licensed music and SFX with per-asset provenance. Prefer cleared cached Pixabay material where appropriate. Embed stock into finished films within its terms; do not bundle standalone restricted stock music or copyrighted meme recordings with the skill. Preserve Content ID and attribution information. A finished soundtrack needs speech where appropriate, balanced music/ambience and synchronized physical effects, followed by final-container loudness and sync checks.

## 9. Optional animation and simulation stacks

Install these only when the brief benefits from them. Every stack needs its own proof and export check; presence in the library is not runtime acceptance.

### Manim and PyBullet

After installing platform-native Cairo/Pango and other prerequisites from the [Manim installation guide](https://docs.manim.community/en/stable/installation.html):

```sh
python3 -m venv .venv-math
.venv-math/bin/python -m pip install --upgrade pip
.venv-math/bin/python -m pip install manim pybullet
.venv-math/bin/python -m manim --version
.venv-math/bin/python -c "import pybullet; print('PyBullet import passed')"
```

LaTeX is an additional dependency for LaTeX-based text/math objects; installing Manim does not install a TeX distribution. Pin the resolved Python dependencies after the selected scene renders. PyBullet GUI and headless capture are separate capabilities. Bake deterministic physics rather than relying on wall-clock simulation during frame export.

### Motion Canvas

The captured Nile lab had Motion Canvas API/reference modules but deliberately lacked its Vite runner after a compatibility/security concern. That is a **snapshot limitation**, not a claim that every current release has the same problem. Inspect the current dependency graph before installation:

```sh
npm view @motion-canvas/vite-plugin version peerDependencies engines
npm view @motion-canvas/core version engines
```

If the selected maintained versions satisfy the environment and the dependency review:

```sh
npm init @motion-canvas@latest
```

Enter the generated directory, inspect `package.json`, then run `npm install` and its documented development script. Do not force vulnerable/incompatible Vite versions or run `npm audit fix --force` as routine setup. Use the already verified Three.js, Blender, Remotion or HyperFrames route if the required runner remains unsuitable. [Official quickstart](https://motioncanvas.io/docs/quickstart/).

### Godot

Use a project-local official executable from [Godot downloads](https://godotengine.org/download/) and preserve its release/version record. Avoid relying on a machine's unrelated Godot project or export templates.

```sh
godot --version
godot --headless --path /absolute/path/to/project --editor --quit
```

Windows can install the editor through `winget install --exact --id GodotEngine.GodotEngine`; macOS can use `brew install --cask godot` when that package manager is already selected. Export templates must match the editor and target. Headless project import does not prove a rendered animation or target export.

### Bevy / Rust

Use the [official Bevy setup guide](https://bevyengine.org/learn/quick-start/getting-started/setup/) for the target OS's graphics/audio/window dependencies and a supported Rust toolchain. With Cargo installed, a new isolated project can start with:

```sh
cargo new my-bevy-film
cd my-bevy-film
cargo add bevy
cargo check
```

Record `rustc --version`, Bevy's resolved release and `Cargo.lock`. Match the bundled skill's API generation to that release. GPU rendering, movie capture, audio output and voxel runtime performance remain separate project-specific tests.

### Additional JavaScript animation tools

Selected projects can add GSAP, Motion, Anime.js, Lottie or a physics library locally. Read the relevant captured skill and upstream license first, then pin the actual dependency selected:

```sh
npm install --save-exact gsap
npm install --save-exact motion
npm install --save-exact animejs
npm install --save-exact lottie-web
```

These are independent choices, not a required combined stack. Some tools assume a wall clock or DOM lifecycle; adapt them to deterministic frame seeking before using them for film export. Package installation alone never validates timing or capture.

## 10. Lemo and optional integrations

Use the captured Lemo-Opuscar source revision, style catalog and [library-specific guide](../references/nile/LEMO_OPUSCAR.md) when available. Its 99 styles are reference entries, not 99 validated renderers. Keep original code/guide licenses and REUSE metadata. Lemo code and guide/style text can have different licenses; the captured guide describes restrictions on commercial redistribution of guide/style material, alongside permission for creating films. A local working copy is not authorization to sell or republish a combined skill product. Review all third-party terms before distribution.

Create Lemo films in a separate project; use the verified local renderer and measured soundtrack route. Do not run upstream automatic setup, updater, model/sample downloader, publish helper or image-agent launcher merely because the source is present. Browser, Python/audio libraries and npm locks are dependencies; models, HDRIs, samples and external providers remain optional and separately checked.

EffectCraft, FilmCraft, FigCraft and other MCP helpers require the matching host and active tools. A generic CLI may have none. Inspect live state and tool schemas when available; otherwise use the renderer chosen for the brief and retain an honest editable-source format. Never invent an MCP endpoint or silently redirect a failed connector to a different account.

## 11. Acceptance after installing a route

1. Record exact tool/package versions and environment locations without secrets.
2. Run an original representative proof shot that exercises the selected style and renderer.
3. Check motion, camera contact and deterministic forward/reverse seeking.
4. Produce a short original export with the intended audio/caption method.
5. Inspect actual final-file video/audio streams, full decode, dimensions/rate/duration, caption timing, loudness and true peak.
6. Record what was installed, imported, rendered, visually reviewed and listened to separately. State untested platforms and capabilities.

The bundle is ready to guide CLI agents immediately. A particular workstation becomes production-ready for a route only after these environment-specific checks pass.

## Primary sources and check log

For the sixteen requested drawing, paper, painting, pixel, fluid, particle,
timeline and mathematical-animation libraries, use [CREATIVE-EFFECTS.md](CREATIVE-EFFECTS.md).
It links the complete pinned setup commands, source kits, licence exceptions,
lockfile and measured readiness. Do not substitute unrelated npm packages with
similar names for papercraft or Manim Community.

Checked December 3, 2026. Registry endpoints are point-in-time metadata; rerun `npm view PACKAGE version engines peerDependencies` before a future deliberate upgrade. No software was installed through this documentation work.

| Source | Checked information |
| --- | --- |
| [Node downloads](https://nodejs.org/en/download) | Current LTS displayed as 26.14.0; official installation/distribution choices |
| [FFmpeg downloads](https://ffmpeg.org/download.html) | 9.1 release dated November 20, 2026; platform build links |
| [Three.js npm latest](https://registry.npmjs.org/three/latest) | `three` 0.187.0 |
| [Three.js installation](https://threejs.org/manual/#installation) | npm/Vite, local serving and same-version add-ons |
| [HyperFrames npm latest](https://registry.npmjs.org/hyperframes/latest) | `hyperframes` 0.10.10; Node >=22.19.0 |
| [HyperFrames README](https://github.com/heygen-com/hyperframes#readme) | CLI scaffold/preview/render and skill-install distinction |
| [HyperFrames CLI](https://hyperframes.heygen.com/packages/cli) | `doctor`, `lint`, `render --output`, browser-path option/environment |
| [Remotion npm latest](https://registry.npmjs.org/remotion/latest) | `remotion` 4.0.548 |
| [Remotion getting started](https://www.remotion.dev/docs) | Scaffold, current OS requirements and template route |
| [Playwright browsers](https://playwright.dev/docs/browsers) | Browser coupling, channels, downloads and cache handling |
| [React Three Fiber installation](https://r3f.docs.pmnd.rs/getting-started/installation) | React/Fiber major pairing and installation |
| [Motion Canvas quickstart](https://motioncanvas.io/docs/quickstart/) | Current initializer; dependency graph must be inspected separately |
| [Manim installation](https://docs.manim.community/en/stable/installation.html) | Platform-specific installation entrypoint |
| [uv installation](https://docs.astral.sh/uv/getting-started/installation/) | Isolated pip installation option |
| [Kokoro-FastAPI](https://github.com/remsky/Kokoro-FastAPI#readme) | CPU/native/container routes, word timestamps and model safeguards |
