# Working examples

Replace every example path and brief with the actual project. Run commands from
the package root unless a block explicitly changes into a project directory.
The original starter scenes are technical examples; they are not finished films.

## A reference-led 60-second original film

```text
Use $nile-animator for a full 60-second English portrait 2.5D comedy.
Read my local reference across its entire runtime. Write enough continuous
natural-speed narration and original causal action for 60 seconds; use varied
reference-led camera changes, word-timed captions, music, ambience and physical
sound effects. Prove the hardest action before rendering. Deliver the final
1080×1920/30fps MP4, captions, editable source and verification evidence.
```

Study `workflow`, `creative`, `content`, `camera`, the selected cartoon/stickman
style and the reference analysis route. Scope the reference's pacing and camera
grammar without copying its content. Draft sufficient text, audition, measure
and revise; do not shorten the requested length or speed speech up to fit it.

## Fresh real-3D Three.js starter

```sh
python3 scripts/new_project.py /absolute/work/mesh-film --engine threejs --duration 2
cd /absolute/work/mesh-film
npm install --ignore-scripts
export NILE_BROWSER=/absolute/path/to/existing/chromium
npm run proof
npm run render
```

The starter has real meshes, perspective, lights, absolute-time animation, frame
capture and a reverse-seek identity check. `out/picture.mp4` remains a silent
technical intermediate. Build the actual story and soundtrack before delivery.
No environment, stock, models or browser binaries are bundled.

## Fresh Blender starter

```sh
python3 scripts/new_project.py /absolute/work/blender-film --engine blender --duration 2
cd /absolute/work/blender-film
blender --background --python scene.py -- --project "$PWD" --proof
blender --background --python scene.py -- --project "$PWD"
ffmpeg -n -framerate 30 -start_number 1 -i out/frames/frame-%04d.png \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart out/picture.mp4
```

Use the actual project's fps. This source creates and saves an editable mesh
scene before rendering. It must run in a fresh background Blender process so it
does not replace a person's open desktop project.

## Add the actual soundtrack and check the final container

After completing measured narration, captions and the mastered mix:

```sh
ffmpeg -n -i out/picture.mp4 -i out/master.wav -map 0:v:0 -map 1:a:0 \
  -c:v copy -c:a aac -b:a 192k -movflags +faststart out/final.mp4
python3 /absolute/path/to/nile-animator/scripts/verify_media.py out/final.mp4 \
  --width 1080 --height 1920 --fps 30 --duration 60 --require-audio \
  --lufs-min -18 --lufs-max -14 --true-peak-max -1 --report evidence/final.json
```

Use 2 seconds for a two-second technical test, or the actual film brief's length
for production. Never conceal mismatched lengths using automatic truncation.
Extract and review final-file frames, action strips and motion; review the actual
encoded soundtrack. Keep the automated report's listening/visual status honest.

## Find any captured method

```sh
python3 scripts/reference.py search "motion canvas"
python3 scripts/reference.py read skill:motion-canvas
python3 scripts/reference.py read skill:lemo-opuscar
python3 scripts/reference.py read references/nile/tools/lemo-opuscar/STYLE_CATALOG.md
python3 scripts/reference.py read video-references
```

Use direct referenced source paths when a dependency needs a specific guide.
Check `manifests/external-files.json` before assuming that a named sample film,
stock track, model or runtime is included. Select only the relevant engine and
guide; the full collection exists for routing, not simultaneous execution.
