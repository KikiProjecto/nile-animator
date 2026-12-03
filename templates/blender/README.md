# Original Blender starter

Run this in a fresh background Blender process. It builds actual mesh geometry,
an animated hero prop, a lit set and a perspective camera. Set story, staging and
soundtrack from the brief; this small demonstration is not a complete film.

```sh
blender --background --python scene.py -- --project "$PWD" --proof
blender --background --python scene.py -- --project "$PWD"
ffmpeg -n -framerate 30 -start_number 1 -i out/frames/frame-%04d.png \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart out/picture.mp4
```

Use the project's actual fps in FFmpeg. `out/picture.mp4` is a silent intermediate.
Add the measured soundtrack and captions, then inspect and verify the final file.
The saved `proof/original-scene.blend` is editable source. Blender API compatibility
must be checked on the target installation; the source Nile host uses Blender 5.3.
