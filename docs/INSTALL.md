# Optional renderer and runtime setup

Installing Nile gives the agent guidance and small original starter scenes; it
does not install Blender, Node, FFmpeg, Python packages, fonts, browser binaries,
MCP bridges, accounts or models. Start with what is already available:

```sh
python3 --version
node --version
npm --version
ffmpeg -version
ffprobe -version
blender --version
python3 scripts/doctor.py
```

Choose a single renderer route for the brief. Read the renderer's official
installation guide, check platform and license requirements, pin versions for an
existing project, and install only what the chosen route needs. An absent
optional tool is a route choice, not a reason to install every package.

For Blender, validate the target version and render a small representative mesh
scene before production. For HTML/Three.js or Remotion, inspect the browser and
GPU route without launching an unreviewed remote installer. The full local
checkout contains additional setup guidance and pinned source evidence.
