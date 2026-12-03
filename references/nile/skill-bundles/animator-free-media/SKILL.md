---
name: animator-free-media
description: Select, stage, credit and mix free local music, sound effects, transitions and original meme-style media from the shared OpenBot media library for animation and video. Use when a video needs reusable background music, timed effects, transition clips or reaction accents without paid APIs or signups.
---

# Free media for animation

Use the shared local media library before downloading or generating another asset. Keep renders offline and project assets reproducible. This skill does not authorize purchases, signups, publishing or scraping copyrighted meme clips or audio.

## Locate and select

The default library is `$HOME/OpenBot/Shared/media-library`; use an explicitly supplied alternative when present. Read its `README.md`, `manifest.json` and CLI help before relying on a format or command. If it is missing, report the missing path and check the existing installation; do not silently replace it with an online paid provider.

```sh
LIBRARY="$HOME/OpenBot/Shared/media-library"
python3 "$LIBRARY/media_assets.py" --help
python3 "$LIBRARY/media_assets.py" list --type music --query lofi
python3 "$LIBRARY/media_assets.py" info original-music-lofi-loop
```

Select by editorial purpose, duration, mood, format and license. Keep music, SFX, voice and visual transitions as separate timeline elements. A catalog entry is not a downloaded asset or proof of rights. Read the selected asset's provenance and license record. Prefer the supplied original/generated assets or assets explicitly covered by the recorded license; preserve required attribution and distinguish third-party work from original meme-style substitutes. Never label a recognizable commercial meme as free merely because it can be downloaded.

## Stage and record

Use an existing project directory, not the global library, for render inputs. The library's `stage` command copies the asset into `assets/library` and records its license/provenance in `assets/ATTRIBUTION.json`.

```sh
python3 "$LIBRARY/media_assets.py" stage original-music-lofi-loop --project "$PROJECT"
python3 "$LIBRARY/media_assets.py" stage original-sfx-pop --project "$PROJECT"
```

Read the returned paths and ledger. Stage the actual transition or meme asset too when one is used. Verify the project-relative `license_file` exists and matches `license_sha256`, just as the asset matches `sha256`. Keep those staged license texts, source records, asset IDs and any edits with the project so a transferred project does not depend on the shared library path. Do not edit shared assets in place or replace existing project files. An approved source registry is a discovery aid; fetch only the assets needed for the project and check their individual terms.

## Place and mix

Write a project audio plan. Example values below are starting points, not a mastered mix:

```json
{
  "music": {"asset": "original-music-lofi-loop", "gain_db": -24, "duck": true},
  "sfx": [{"asset": "original-sfx-pop", "at": 0.5, "gain_db": -10}]
}
```

Use the documented local CLI to mix a rendered video into a new output. Preserve any existing narration and captions. Duck music under speech, put effects on actual visual events and keep transition duration inside the shot plan. For a visual transition clip, inspect its aspect ratio, transparency/background and duration before composing it; an audio whoosh alone is not a visual transition.

```sh
python3 "$LIBRARY/media_assets.py" mix "$INPUT" --plan "$PROJECT/audio-plan.json" --output "$OUTPUT" --project "$PROJECT"
```

## Verify delivery

Check the actual output, not only a successful command:

- Use `ffprobe` to check video/audio streams, resolution, duration and frame rate. Decode the entire file with `ffmpeg`.
- Measure the final mix's integrated loudness and true peak. Choose a target for the deliverable; a narration-led short can start around -16 LUFS with true peak at or below -1 dBTP, then check intelligibility. Do not report this as a platform requirement.
- Inspect frames before, during and after visual transitions. Check timing, cropping and captions against the real timeline.
- Check the staged files and attribution ledger agree with the assets actually used. Include the ledger with editable project delivery.
- State what was rendered and measured. Do not claim listening checks, universal rights clearance, an exhaustive internet collection, service readiness or viral performance without evidence.
