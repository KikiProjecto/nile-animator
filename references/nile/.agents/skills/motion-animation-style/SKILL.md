---
name: motion-animation-style
description: Universal motion, animation, and visual style skill for video generation. Use when making, editing, animating, captioning, voice-overing, or sound-designing any video (reels, shorts, explainers, SaaS demos, ads, motion graphics). Covers toolchain (Remotion, HyperFrames, Motion Canvas, three.js, GSAP), voiceover (edge-tts, Resemble, ElevenLabs), rendering (ffmpeg, headless Chrome), and style systems. Default skill for all agents and OpenBot.
---

# Motion, Animation & Style — Unified Skill

Default skill for any video task. Covers planning, animating, styling, voiceovering, and rendering motion graphics and edited videos on the user's local machine.

## When to use
- "Make / animate / edit / caption / voice / sound-design a video"
- Reels, shorts, explainers, SaaS demos, ads, motion graphics, talking-head edits
- Any request that needs a finished MP4/MOV

## Toolchain (pick by need)
- **Remotion** (React): frame-accurate composition, `<Audio>`, `<Sequence>`, `staticFile`. Render: `npx remotion render src/index.ts <id> out.mp4 --codec=h264 --audio-codec=aac`.
- **HyperFrames** (HTML→MP4): for HTML/CSS/GSAP animations, contact sheets, safe-area guides.
- **Motion Canvas / Revideo**: code-driven animation with timeline.
- **three.js + GSAP**: 3D scenes, procedural characters, low-poly/voxel styles.
- **ffmpeg**: mux, trim, concat, loudness, silence detect, frame extract.
- **Playwright/Chromium**: headless render, screenshots, asset grabbing.

## Voiceover
- Free, no key: `edge-tts` (Microsoft Edge voices). Install: `python3 -m venv .venv-tts && .venv-tts/bin/pip install edge-tts`. Run: `.venv-tts/bin/edge-tts --voice en-US-AndrewNeural --text "..." --write-media out.mp3`.
- Paid, high quality: Resemble.ai (needs credits; auth `Authorization: <key>` raw to `f.cluster.resemble.ai/synthesize`), ElevenLabs.
- Word timings: Parakeet (local, ~1 GB) via `kit/words.py`, or Resemble's `audio_timestamps`.

## Style systems
- Pick one aesthetic per video: minimal black/white line art, Kurzgesagt flat vector, low-poly PS1, Minecraft voxel, 3D cartoon explainer (Zack D. Films), stick-figure cartoon, or brand-driven (brand.md + MOTION.md).
- Always set format: vertical 9:16 (1080×1920) for reels/shorts; 16:9 (1920×1080) for demos.
- FPS 30. Duration 30–55 s for shorts, 5–90 s for demos.
- Instagram safe area: keep key content within central ~1080×1350, avoid top/bottom 200 px.

## Workflow
1. Understand: type, audience, tone, duration, format, style.
2. Write script (voiceover first, before audio).
3. Plan scenes: one key idea per scene, visual per line, transitions.
4. Generate audio (TTS), measure durations, fit to scene windows.
5. Build composition (Remotion/HyperFrames), sync visuals to audio timings.
6. Preview (dev server / contact sheet), check frames.
7. Render MP4 (H.264 + AAC), verify loudness (mean ~-24 dB, peak ≤ -5 dB, no clipping), attach.

## Rendering rules
- Always render to MP4 (H.264 video + AAC audio), `--movflags +faststart`.
- Verify with ffprobe: duration, codecs, dimensions, audio present, non-silent.
- Loudness check: `ffmpeg -af volumedetect` → mean_volume / max_volume; max_volume should not exceed -1 dB.
- Silence check: `ffmpeg -af silencedetect` to confirm speech in each scene.

## Audio placement
- Use per-scene audio cues timed to beat start frames (Sequence + Audio in Remotion, or adelay + amix in ffmpeg).
- Add ~200 ms lead before speech; keep gaps between segments ≥ 0.3 s.
- Never let speech overlap scene boundaries.

## Common pitfalls
- Version lockstep: all Remotion packages must share one version; zod must be exact.
- `tsconfig.json` required for Remotion projects.
- Chrome download needed for headless render (Playwright).
- Resemble needs credits; fall back to edge-tts when blocked.
- Never guess file paths or button locations; verify with ls/grep.

## Output checklist (before saying done)
- [ ] MP4 exists at stated path
- [ ] ffprobe: video + audio streams, correct duration/dims
- [ ] Loudness within range, no clipping
- [ ] Speech in every scene window
- [ ] Visual frame checked
- [ ] File attached to response

## Terms (quick)
- TTS = text-to-speech · mux = combine video+audio · AAC = audio codec · Sequence/Audio = Remotion timed media · adelay = ffmpeg audio delay · contact sheet = grid of frames for QA
