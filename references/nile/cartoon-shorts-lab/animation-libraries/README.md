# Animation libraries lab

Isolated Node environment for optional animation helpers. It does not alter global Node packages or Nile's existing Remotion projects. Install with `npm ci` after the lockfile exists; use `npm install` only to refresh the lockfile intentionally.

## Routing

- Interactive 3D: `three`, `@babylonjs/core`, or existing Remotion/Three setup.
- React post effects: `@react-three/postprocessing`; use `three-mesh-bvh` for accelerated mesh queries.
- UI motion and easing: `motion`, `animejs`, `shifty`, `ola`, or `@createjs/tweenjs`.
- Canvas and vectors: `konva`, `two.js`, `gifenc`.
- Shader composition: `gl-react`.
- Web audio: `tone`.
- Particle effects: `proton-engine`.
- Browser-side encoding: `@ffmpeg/ffmpeg` with `@ffmpeg/core`; see licensing note below.
- Code-driven timeline animation: Motion Canvas core/2D/UI packages are installed. The Vite plugin is intentionally omitted: its declared Vite 4/5 peer conflicts with patched Vite versions needed to avoid vulnerable dev-server releases. Treat it as API/reference material until upstream publishes a compatible plugin.
- HTML-defined 3D: `lume` is prerelease and its package entry currently fails a Node import due to a `classy-solid` export mismatch; do not route production work to it until corrected upstream.
- Manim and PyBullet are kept in `../envs/manim-pybullet`; Blender, FFmpeg and Remotion are existing system/project tools and are not duplicated here.
- Godot is a portable executable in `../tools/godot/`.

## Licensing and maturity

Review each dependency's exact license before shipping a product that bundles it. The ffmpeg.wasm wrapper and its `@ffmpeg/core` are separate: the core package is GPL-2.0-or-later, so it is intentionally isolated and must not be copied into a project without a licensing decision. `@createjs/tweenjs` and LUME are prerelease builds in this install. Shifty imports on Node 26 but declares Node 22.18.0 specifically, so treat that engine mismatch as a caution. A successful package import proves module loading only, not production suitability or visual correctness.

## Safety and provenance

Source repositories under `../sources/` are pinned checkouts for reading. Do not run their installers, browser downloads, model downloads, telemetry, cloud, upload, publishing or credential workflows without a task-specific authorization and review. Creator performance claims and reference footage are not independently verified. Make original stories, characters, sets and shots.
