# Original Three.js starter

This is a three-mesh technical scene, not a completed story. Set the project
style, script and measured audio before production. The package pins the current
Nile lab Three.js version; it does not upgrade an existing film's renderer.

```sh
npm install --ignore-scripts
export NILE_BROWSER="/absolute/path/to/existing/chromium"
npm run proof
npm run render
```

Proof renders three frames and checks reverse seeking. Full render writes silent
`out/picture.mp4`. Add original or licensed sound and captions, then verify the
actual final MP4. FFmpeg and a compatible existing Chromium are required. No
browser, model, stock media or account is installed automatically. Generated
projects should retain their new `package-lock.json`.
