# 2.5D Motion Studio Reference

Source reviewed: [Dumble, “How to build a 2.5D motion studio with Opus 5.5 (Full Course)”](https://x.com/Y0urDumble/status/2115164938884862375), accessed November 25, 2026.

This is a reference analysis, not a claim that the referenced channel's pipeline is known or reproducible. The article itself says the original production pipeline is unknown. Do not copy its characters, designs, script, story, footage, or channel identity. Treat view counts, dates, model claims, and platform-policy summaries as unverified until independently sourced.

## Production grammar to reuse

- **Format:** portrait 1080x1920, 30 fps, roughly 55-70 seconds when the request calls for a short.
- **Technique:** flat 2D character artwork composited into genuinely lit 3D sets. Call this 2.5D, not full 3D.
- **Story:** one source-backed history/science idea, one narrator, a hook in the first line, a payoff in the last line.
- **Shot contract:** one shot per idea, usually 1.5-3 seconds; record global frame ranges, words covered, set, framing, camera move and reason, character acting, hero prop, and physical sound cue.
- **World build:** block grey geometry, light with a motivated key and warm practicals, then dress with varied materials and props. Reuse 3-5 sets instead of making a new set for every shot.
- **Hero prop:** build the object the story is about as a real 3D asset, bevel edges, add material wear, and make a multi-angle proof sheet before placing it in a set.
- **2D integration:** use flat/shadeless planes or image parts, with a soft contact shadow so the character sits in the set without receiving realistic 3D shading.
- **Acting:** write a thought, anticipation, action and hold for each shot. Avoid idle bouncing; let eye and mouth changes lead the motion on stressed words.
- **Captions:** use measured word timestamps, 1-2 words at a time, bold high-contrast text inside the 9:16 safe area. Reserve pop or emphasis motion for stressed words.
- **Sound:** keep narration on top, music underneath, and effects only for physical events. Place cues by frame and verify the transient lands on the intended frame.
- **Review loop:** make a one-frame-per-second contact sheet and a 360px phone sheet, list defects by timestamp, fix the three worst, and re-render only the affected frame ranges before a final full export.

## Nile workflow integration

Use this guide when the deliverable is an original history/science short, animated explainer, or story episode that benefits from a 2.5D look. Add a project style contract with:

1. actual technique (`2.5D`: flat 2D planes over 3D sets),
2. renderer (`Blender`, `Three.js`, `Remotion`, or another verified route),
3. set count and hero prop,
4. shot/frame contract and measured narration timing,
5. caption safe-area and emphasis rules,
6. source and asset ledger,
7. proof-shot and contact-sheet acceptance checks.

EffectCraft can help with editable titles, overlays, keyframes and compositing, but it does not prove mesh-based 3D. Use the renderer that actually owns the scene, then apply the normal MP4, audio, caption and final-frame checks.

## Existing local tool map

| Tool | Local state | Reuse path / command | Boundary |
| --- | --- | --- | --- |
| Blender | **Usable** | `/usr/bin/blender`; `blender --version` -> 5.3.0 | MCP control still needs project-specific preflight |
| Remotion | **Usable in projects** | Nile `my-video/node_modules/.bin/remotion` -> 4.0.545; `/home/kiki/Videos/remotion/rec/node_modules/.bin/remotion` -> 4.0.536 | Use the project-local binary; do not mix package versions |
| Remotion Lottie/Three | **Usable in rec** | `/home/kiki/Videos/remotion/rec/node_modules/@remotion/lottie` 4.0.536; `@remotion/three` 4.0.536 | No standalone global CLI |
| Lottie Web | **Usable in rec** | `/home/kiki/Videos/remotion/rec/node_modules/lottie-web` 5.13.0 | Browser/runtime package, not a CLI |
| HyperFrames | **Usable locally** | `/home/kiki/open-design/apps/daemon/node_modules/.bin/hyperframes` (also `/home/kiki/open-design/node_modules/.pnpm/node_modules/.bin/hyperframes`); `--version` -> 0.8.1 | Local project/runtime; cloud publish/auth remain out of scope |
| GSAP | **Usable in open-design** | `/home/kiki/open-design/node_modules/.pnpm/gsap@3.14.2/node_modules/gsap` 3.14.2 | No install into Nile workspace; use only when the owning project already provides it |
| MotionCanvas | **Not found** | No command or installed package found | Do not claim ready |
| Theatre.js | **Not found** | No command or `@theatre/*` package found | Do not claim ready |
| OpenCut Classic | **Wrapper present** | `/home/kiki/OpenBot/Agents/agent-25413c05-83e9-4ef5-9510-cbd3a317f79b/helper-tools/bin/opencut --help` | Classic source and dependencies are present for Jason's helper; foreground editor only, not independently verified here |

All checks above were read-only. No packages, models, accounts, cloud jobs, renders or files outside this workspace were changed.

## Guardrails

- Import the **method**, not the reference content.
- Keep the user's requested style and renderer honest: 2.5D is not full 3D.
- Verify every factual claim in `sources.md`; mark estimates and creative decisions.
- Keep source and asset licenses with the project. Prefer the shared free-media library for music, SFX and transitions.
- Do not install from the article's commands automatically. Read the repository, check local availability, and get approval before network installs or paid/service-dependent setup.
