---
name: animation-libraries
description: Route animation and interactive-motion tasks to isolated local tools including Three.js, Babylon.js, Motion Canvas, easing, canvas, audio and WebAssembly FFmpeg.
---

# Local animation library router

Read `cartoon-shorts-lab/animation-libraries/README.md` and its package manifest before selecting an optional dependency. The pinned local runtime is only a toolbox; use the smallest renderer that fits the deliverable and keep project dependencies separate. Existing Blender, FFmpeg, Remotion and EffectCraft installations should be reused when appropriate. Check `cartoon-shorts-lab/README.md` for per-tool readiness and the Motion Canvas runner limitation.

Readiness means an import/CLI check passed; it does not mean a rendered animation is visually approved. For any video, follow `ANIMATOR_WORKFLOW.md`, make a proof render, inspect frames and verify the final media. Check package licenses before distribution. Do not bundle `@ffmpeg/core` (GPL-2.0-or-later) into another product without an explicit licensing decision. Treat prerelease TweenJS and LUME as experimental. Do not execute upstream install scripts, download models/browsers, access secrets, invoke paid services, upload or publish without specific user authorization.
