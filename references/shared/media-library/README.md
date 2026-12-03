# Shared free media library — Jason and Nile

Installed 2026-11-25. Local selection and rendering require no account, API key,
subscription or network. Use Python 3 and system FFmpeg/ffprobe.

## What is installed

411 catalogued assets: 91 music files (85 short Kenney jingles, four original
background loops, two OpenGameArt music loops); 310 sound effects (292 Kenney
audio files, 18 original synthesized effects); six original vertical reaction
cards with sound; four original full-screen transition stingers.

Music moods: lo-fi, ambient, upbeat, playful, adventure, 8-bit battle. Effects
include interface clicks/notifications, impacts/footsteps, retro sounds, whoosh,
riser, downer, boing, sparkle, glitch, coin, synthetic scratch, dramatic hit,
synthetic tiny violin, suspense, countdown, success and error. These original
reaction sounds are not recordings from famous memes.

The six 720×1280 reaction clips contain original typographic jokes: plot twist,
one quick edit, loading excuse, wait what, small win, and deadline. Four 720×1280
stingers are white flash, black flash, wipe and glitch; they are full-screen cuts,
not transparent overlays. Choose the style against the brief; do not add flashes
to a brief that requests calm or reduced motion.

## Find, stage and use

```sh
python3 /home/kiki/OpenBot/Shared/media-library/media_assets.py list --type music --query ambient
python3 /home/kiki/OpenBot/Shared/media-library/media_assets.py list --type sfx --query whoosh
python3 /home/kiki/OpenBot/Shared/media-library/media_assets.py list --type meme
python3 /home/kiki/OpenBot/Shared/media-library/media_assets.py info original-sfx-boing
python3 /home/kiki/OpenBot/Shared/media-library/media_assets.py stage original-meme-plot-twist --project /absolute/existing/project
```

`stage` checks the library checksum, copies the asset and its license evidence
into `PROJECT/assets/library/`, and writes `PROJECT/assets/ATTRIBUTION.json`.
Original sources and previous project assets are preserved. Search metadata is
for selection, not a guarantee of fit; audition each chosen file.

Audio-plan JSON (example, use actual clip-relative placement times):

```json
{
  "source_gain_db": 0,
  "music": {"asset": "original-music-lofi-loop", "gain_db": -24, "duck": true},
  "sfx": [
    {"asset": "original-sfx-pop", "at": 0.5, "gain_db": -10},
    {"asset": "original-sfx-success", "at": 2.5, "gain_db": -12}
  ]
}
```

```sh
python3 /home/kiki/OpenBot/Shared/media-library/media_assets.py mix INPUT.mp4 --plan AUDIO.json --output NEW.mp4 --project PROJECT
```

The mix keeps source speech, loops the music to fit, applies short fades, reduces
music under source audio (sidechain ducking), places SFX at clip-relative times,
and limits peaks to about −1.5 dBFS. Video is copied without re-encoding. Outputs
are new files, followed by full decode and duration checks. This is peak limiting,
not a claim of precise final integrated loudness. Listen and measure the final
mix before delivery; source noise/music may also trigger ducking. Gains are
conservative starting points, not universal loudness matches across all assets.

Jason: `plan.json` accepts an `audio` object as above, applied separately to each
clip; a clip's `audio` overrides the plan, and `audio: null` disables it. Audio
files are staged and hashed before export/checkpoint calculation. Render retries
reject changed assets instead of silently reusing different soundtracks. Montage
uses the existing five FFmpeg transitions (fade, dissolve, wipeleft, slideright,
circleopen); stingers can also be staged and used as source clips.

Nile: stage selected files before composing. Use staged paths in the animation
timeline or use the shared mixer on the finished animation. Account for placement,
narration and transition timing in the actual renderer. Read Nile's
`ANIMATOR_WORKFLOW.md` and `animator-free-media` skill for the verified integration.

## Provenance and rights

All installed audio/video assets are CC0-1.0. `manifest.json` records each asset's
author, official source, license evidence, duration, tags and SHA-256. `sources.json`
records original archive hashes. `downloads/` preserves the four official Kenney
ZIPs, and `licenses/` holds their original license text plus source-page snapshots.
OpenGameArt source pages are preserved with creator and CC0 evidence. Original
synthesis and cards are dedicated under `licenses/ORIGINALS-CC0.txt`; no third-party
audio/video samples were used. Font binaries are not redistributed.

Official sources:

- https://kenney.nl/assets/music-jingles
- https://kenney.nl/assets/interface-sounds
- https://kenney.nl/assets/impact-sounds
- https://kenney.nl/assets/digital-audio
- https://opengameart.org/content/happy-adventure-loop (TinyWorlds)
- https://opengameart.org/content/8-bit-battle-loop (Wolfgang_)
- https://creativecommons.org/publicdomain/zero/1.0/

CC0 permits commercial reuse without mandatory attribution; provenance is still
carried into projects. No platform-specific licensed music, copyrighted movie/TV
quotes, famous meme recordings, or “free download” assets with unclear rights are
included. A URL or popularity does not establish a reuse license.

## Maintenance

`build_originals.py` creates original synthesis/cards/stingers; `install_packs.py`
fetches the reviewed official public downloads and builds the index. No installer
executes downloaded code. Render commands never fetch assets. Do not delete or
replace the library or prior exports as a cleanup step. Do not rerun an installer
to accept tampered files: restore from the recorded archive hashes or make a new
version. MP3/OGG encoder padding can create audible loop seams; check before use.

`verification.json` contains actual validation results. Scope is a useful installed
starter library and expandable workflow, not every free resource on the internet.
