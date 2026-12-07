<div align="center">
  <img src="docs/assets/nile-animator-icon.svg" width="112" height="112" alt="A grass-green hexagon gently moves while its two white-circle eyes glance and blink.">
</div>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/nile-animator-title-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/nile-animator-title-light.svg">
    <img src="docs/assets/nile-animator-title-light.svg" width="840" alt="nile-animator — custom solid lettering with a flowing green ripple.">
  </picture>
</div>

<p align="center">
  <strong>From the first idea to the final frame.</strong><br>
  2D animation · 2.5D scenes · real 3D · narration · captions · sound
</p>

<p align="center">
  <a href="#install-with-npx">Install</a> ·
  <a href="#use">Start creating</a> ·
  <a href="docs/BLENDER.md">Blender</a> ·
  <a href="docs/CONTENTS.md">Explore the library</a>
</p>

---

A compact agent skill for complete 2D, 2.5D and real 3D animation, narration,
captions, sound and verified delivery. The repository root contains **504 named
skill guides**, **366 indexed Blender method guides**, supporting Markdown,
small Blender Python helpers, an executable Rickstyle kit, starter scenes and source notices.
It also retains the complete **71-file Animated Shorts Kit**, including its
Lite/Full source engine, guides, libraries, checkers, tools and lockfile.
Renderers, dependencies, models, media and large upstream source libraries stay
outside the install package.

## Install with npx

Nile uses **one installation method: the official Skills CLI through npx**.
Run this in the project where you want to use Nile:

```sh
npx skills@1.10.1 add KikiProjecto/nile-animator --skill nile-animator --copy
```

Choose your agent when prompted. Requires Node.js 22.20.0 or newer and Git;
Python 3.10+ runs Nile's verification and helpers. The CLI version is pinned to
the checked release. Use the destination printed by the CLI and verify it:

```sh
python3 -B /path/printed/by/skills/nile-animator/scripts/verify_compact.py
```

For Codex project scope, add `--agent codex`. Add `--global` only when you want a
user-wide installation. Review any replacement prompt to preserve a customized
existing install. [Installation and updates](docs/INSTALL.md) use the same CLI.

The repository root is the compact skill. Full source trees, renderers and media
are kept outside it, because the Skills CLI can clone a repository before
selecting a subdirectory. Updates reach remote users after the reviewed changes
are published to GitHub; a local working-tree change does not publish itself.

## Use

Nile includes a command line for browsing and checked updates. Set `NILE_SKILL`
to the installed folder printed by Skills CLI, then expose its bundled launcher:

```sh
export NILE_SKILL="/absolute/path/to/installed/nile-animator"
export PATH="$NILE_SKILL/bin:$PATH"
nile-animator explain
nile-animator list
nile-animator style list
nile-animator audio list
nile-animator update --check
```

`nile-animator update` stages the latest GitHub snapshot through the same npx
route, checks compact integrity, preserves a backup and updates only this install.
Tables render through Glow when it is available; Markdown and JSON work without
it. See [all commands, activation and update safeguards](docs/CLI.md).

Ask the CLI agent to read [SKILL.md](SKILL.md) and the mandatory
[graphics quality contract](GRAPHICS_QUALITY.md). Require per-asset shadows,
grounded animation and checked per-shot evidence before final acceptance.
Then load only the selected route:

```sh
python3 -B scripts/reference.py read workflow
python3 -B scripts/reference.py search blender
python3 -B scripts/reference.py read skill:blender-core
python3 -B scripts/reference.py read rickstyle
python3 -B scripts/reference.py read animated-shorts
python3 -B scripts/animated_shorts.py verify --json
python3 -B scripts/reference.py read stickman-whatif
python3 -B scripts/stickman_whatif.py verify
python3 -B scripts/doctor.py
```

Supporting Markdown and default Blender scripts are included. Optional upstream
assets, non-Blender runtime helpers and full source examples may still require
the separately preserved full source library. A guide does not activate MCP,
install a renderer, authenticate an account or establish production readiness.

The [complete Stickman What-If kit](docs/STICKMAN-WHATIF.md) preserves all six
original ZIP files and sixteen exact embedded files, including both rater
variants and the supplied MIT notice. Its verify/scaffold/doctor helper keeps
upstream setup and production instructions inert. Current Nile rules govern
duration, natural voice, captions, soundtrack and final-file acceptance.

- [Production contract](docs/OPERATING.md)
- [Contents and limits](docs/CONTENTS.md)
- [Blender guidance](docs/BLENDER.md)
- [Rickstyle resources and proof rendering](docs/RICKSTYLE.md)
- [Complete Animated Shorts Kit and portable scaffold](docs/ANIMATED-SHORTS.md)
- [Rights and notices](docs/DISTRIBUTION.md)
- [Refresh and release](docs/MAINTENANCE.md)

The full local library is preserved separately at
`~/Projects/nile-animator-full-source-20261205/` on the originating workstation.
It is optional for routine skill installation. No repository or release is
published by these files.

The [complete Theo catalog](docs/THEO-CATALOG.md) adds all twenty supplied methods,
fonts, assets, examples and exact embedded source. Read supplementary original
links with the [packed reference reader](docs/PACKED-REFERENCES.md) or materialize
a fresh external tree. The npx installation/update route and compact caps stay unchanged.
