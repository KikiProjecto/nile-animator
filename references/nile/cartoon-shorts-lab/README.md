# Nile animation toolkit

This lab adds locally installed tools and source-linked skill guidance without changing Nile's existing Remotion, HyperFrames, Blender, FFmpeg, EffectCraft, media-library, or style-catalog installations. The production entrypoint remains `../ANIMATOR_WORKFLOW.md`; the full skill index remains `../ANIMATOR_SKILLS.md`.

## Source inventory

| Source | Local copy | Revision or license | Use |
| --- | --- | --- | --- |
| `caesarscales/ricksclips-style` | `ricksclips-style/` | Kit LICENSE says MIT; supplied X post | Blender 2.5D reference and demo |
| `mromidev/claude-animated-shorts` | `sources/claude-animated-shorts/` | `e3b817b6afc6cd413466d43f11ba31209e034bbf`, MIT | Cartoon-short production method and references |
| `fahniazz/claude-shorts-skills` | `sources/claude-shorts-skills/` | `630564ad8b879b934688bd49393fb8623c38537f`, MIT | Cartoon short, captions, Minecraft short/story guidance |
| `JuneYaooo/rea-video` | `sources/rea-video/` | `c11f1bd8fd3edd26a40e8f45be828be685417700`, Apache-2.0 | Offline-first reference-video analysis CLI |
| Three.js, Blender, Bullet, BVH, postprocessing, gl-react, anime.js, Motion Canvas, Tone, FFmpeg/WASM, and motion/easing libraries | `animation-libraries/` | Exact package versions pinned in `package.json` and `package-lock.json` | Optional local library toolbox |

The triggering references were Caesar Scales' [X post](https://x.com/caesarscales/status/2125199782557991411), the two [FLXRNC posts](https://x.com/flxrnc/status/2125681086722097551) and [second post](https://x.com/flxrnc/status/2120207374250049675), the [Seeconvm tool list](https://x.com/seeconvm/status/2122405510779375668), and the user-supplied GitHub repositories above. Creator views, style measurements and success claims remain creator-reported and are not independently verified.

## Installed runtimes

| Runtime | Location | Checked result |
| --- | --- | --- |
| Blender 5.3.0 | Existing `/usr/bin/blender` | Built the kit's Blender scene and rendered six 1920x1080 EEVEE demo stills. Reviewed `ricksclips-style/blender/demo/contact-sheet.jpg`. |
| FFmpeg 9.1 | Existing system install | Used for contact sheet and complete Manim MP4 decode. |
| Godot 4.7.2 stable | `tools/godot/Godot_v4.7.2-stable_linux.x86_64` | Portable binary version check passed. |
| Manim Community 0.22.1 | `envs/manim-pybullet/` | Rendered a 1.60-second 854x480 H.264 motion test; full decode passed. LaTeX-backed scenes were not tested and TeX is not installed. |
| PyBullet 3.2.7 | `envs/manim-pybullet/` | Headless DIRECT physics smoke test passed: a box fell under gravity. |
| Rea-video 0.1.0 | `envs/rea-video/` | CLI help and imports passed with OpenCV headless + ONNX Runtime. No reference video, local AI model or remote service was run. |
| Node libraries | `animation-libraries/node_modules/` | The import script passes for Node-compatible packages. Browser bundles were path-checked only; they need task-specific browser tests. `npm audit` reports zero vulnerabilities for the current lockfile. |

## Readiness limits and safety

- The `@motion-canvas/core`, `@motion-canvas/2d` and `@motion-canvas/ui` packages are installed. The `@motion-canvas/vite-plugin` is intentionally omitted: its declared peer supports Vite 4/5, while the patched Vite needed to avoid known development-server advisories is outside that declared range. Do not force the peer or fall back to a vulnerable Vite; use Remotion/HyperFrames until the plugin supports a patched Vite.
- LUME is prerelease. Its Node import currently fails because the resolved `classy-solid` package lacks an export requested by LUME. Do not route a render to it until a browser build passes.
- Shifty imports here, but its package metadata declares Node 22.18.0 specifically; this host's Node 26.13.1 raises an engine warning. Keep it optional until the target project proves compatibility.
- `@createjs/tweenjs` and `@ffmpeg/core` are browser-oriented. The package entries resolve, but neither has been executed in a browser. `@ffmpeg/core` is GPL-2.0-or-later even though the wrapper package is separately licensed; do not bundle it into a deliverable without a licensing decision.
- The bundled kit's generic `kit/tools/setup.sh` was not executed: it includes `rm -rf /tmp/_three` and `rm -rf /tmp/_t3`, which can delete unrelated host data. Its safe documented Blender demo path was run directly. No web renderer/browser downloads, TTS keys, paid services, model downloads, uploads or publishing were used.
- The supplied shorts skills include optional paid or external workflows, style measurements and agent-install scripts. These local entries are reference guidance only. Use original scripts, characters, footage, assets and shots; the current animator workflow and user approvals control.

## Project commands

Run Node imports from `animation-libraries/`:

```sh
npm ci
npm run check:imports
npm audit
```

Use the Python binaries by absolute path; no activation is required:

```sh
cartoon-shorts-lab/envs/rea-video/bin/rea-video --help
cartoon-shorts-lab/envs/manim-pybullet/bin/manim --version
```

For the Blender source demo, the existing result is in `ricksclips-style/blender/demo/`. Rerender using the documented commands in that folder's README, after reading the safety notes above.
