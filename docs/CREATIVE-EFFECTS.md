# Sixteen creative animation libraries

Use `python3 scripts/reference.py read effects` from the package root. This loads
the [complete integration guide](../references/nile/CREATIVE_EFFECTS.md) with
portable paths. Set `NILE_ROOT` in its shell examples to this package's absolute
`references/nile` directory. The source library travels with the skill.

The [registry](../references/nile/creative-effects/registry.json) includes all
sixteen repository URLs, exact commit pins, entrypoints, licences, dependency
choices and limits. The [readiness report](../references/nile/creative-effects/readiness.json)
records tests separately from source availability; the [browser proof](../references/nile/creative-effects/verification/browser-check.png)
is a sampled technical check with original artwork.

| Group | Included routes | How to use |
| --- | --- | --- |
| Drawing / acting | Rough.js, anidoodle, line-art-animation | Seeded paths, drawing order, pose/contact checks |
| Material / painting | Sakuga VFX, papercraft, huashu-art-motion | Selected source skill, coherent style and original characters |
| Effects | pixelfx, WebGL Fluid, three.quarks | Selected effect modules, fixed simulation steps and explicit replay |
| Creative coding | p5.js, Zdog | Canvas/SVG proofs; name pseudo-3D illustration accurately |
| Timelines / playback | Anime.js, GSAP, Lottie | Paused deterministic seeking and actual output checks |
| Editable code films | Motion Canvas, Manim Community | Isolated project and compatible runtime/optional TeX |

The checked JavaScript dependencies are reproducible from the captured
[manifest](../references/nile/creative-effects/runtime/package.json) and
[lockfile](../references/nile/creative-effects/runtime/package-lock.json).
Installed `node_modules` are excluded. The guide provides both toolbox and
selected-package install commands, plus source-kit routes. No credentials,
accounts, models, browsers or services are transferred by installation.

New technical checks passed for Rough, Anime, GSAP, Zdog, Quarks, p5, Lottie,
Sakuga and pixelfx. The 244 pixelfx modules imported, and seeded campfire pixels
moved and repeated. This is not certification of every effect or film workflow.
Manim's earlier short MP4 check was reused. Motion Canvas's Vite runner remains
uninstalled pending compatible dependency review; its API/reference sources are
present. The other full source-kit film exports remain untested in this pass.

p5's prebundled browser build is the checked route; its default module bundling
failed and its default translation loader attempted missing local/CDN resources.
The drawing/seek tests passed. Audit/localize that loader for offline use.

Huashu demo-character images and pixelfx's reserved gallery font are omitted
with hashes and reasons in [the exclusion manifest](../manifests/external-files.json).
GSAP has custom terms, p5 is LGPL-2.1, and other licences remain adjacent to
source. Read [distribution scope](DISTRIBUTION.md) before sharing the package.
