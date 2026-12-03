---
name: remotion-short-video
description: >
  Scaffold and render vertical short-form videos (9:16, 1080x1920, 30fps,
  40-55s) with Remotion. Ships a working hand-drawn explainer composition
  with a sprite-sheet character, speech bubble, animated props, and beat
  timing that scales with duration. Use for TikTok/Reels/Shorts explainers,
  product demos, or any animated vertical clip rendered locally.
example-prompt: >
  Create a 45s vertical (9:16) explainer video using this stickman drawing.
---

# Remotion Short Video Skill

## What it produces

A locally rendered MP4: 1080x1920 (9:16), 30 fps, 40-55s, H.264.
No APIs, no keys, no external services.

## Workflow

1. Scaffold:
   ```bash
   bash <skill>/scripts/scaffold-remotion.sh my-video
   ```
2. Edit `src/Explainer.tsx` — the `BEATS` table holds each beat's `line`
   (bubble text), `pose`, `label`, and cumulative `end` fraction (0-1). The
   `Prop` component maps each `id` to its on-stage visual.
3. Render:
   ```bash
   cd my-video
   npx remotion render src/index.ts OpenBotExplainer out/video.mp4
   ```
4. Inspect stills before committing to a full render:
   ```bash
   npx remotion still src/index.ts OpenBotExplainer out/f.png --frame=600
   ```
5. ffprobe the result: 1080x1920, 30 fps, duration in 40-55s.

## Duration

`SHORT_VIDEO_DURATION` (seconds, 40-55, default 45) is read at bundle time by
`src/Root.tsx` and clamped. Beats are expressed as fractions of the total, so
all durations in range work without retiming:

```bash
SHORT_VIDEO_DURATION=52 npx remotion render src/index.ts OpenBotExplainer out/video.mp4
```

## Composition

- `src/index.ts` - `registerRoot(RemotionRoot)`
- `src/Root.tsx` - composition `OpenBotExplainer`, 1080x1920, fps 30
- `src/Explainer.tsx` - stage, progress bar, bubble with animated waveform,
  character, props, footer; all timing derives from `useCurrentFrame()`
- `public/stickman.png` - example 4x2 sprite sheet (200x272 cells); replace it
  with any sheet and update `SHEET` + the `POSES` map

## Character animation

Character comes from a sprite sheet cropped per cell (an `Img` shifted by
negative offsets inside an `overflow: hidden` box). The bundled sheet is
pre-keyed to transparent ink (`alpha = clamp((240 - luminance) / 50)`), so no
blend mode is needed; a white-background sheet shows a rectangle unless keyed
the same way. Talking alternates the resting pose with the `talk` pose every 8
frames plus a sinusoidal bob and tilt. No image generation needed.

## Gotchas (verified)

- The `remotion` package has no CLI bin — install `@remotion/cli` too.
- Keep all `@remotion/*` versions in lockstep; a mismatch surfaces as
  `defineConfig is not a function` or a `zod` peer error.
- `tsconfig.json` is required at the project root or the CLI refuses to bundle.
- Use `Config.set*` from `@remotion/cli/config` in `remotion.config.ts`
  (`defineConfig` is only for `@remotion/studio` project config).
- First render downloads Chrome Headless Shell; needs network once.
- Static assets must live in `public/` and be loaded with `staticFile()`.

## Verification

```bash
node_modules/@remotion/compositor-linux-x64-gnu/ffmpeg -i out/video.mp4 2>&1 | grep Stream
```

Expect `Video: h264 ... 1080x1920 ... 30 fps`. Then extract a few frames
(`-ss <s> -frames:v 1`) and check bubble text fits, the character is not
clipped, and props do not cover the character's face.
