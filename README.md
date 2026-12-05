<div align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/nile-animator-icon-still.svg">
    <img src="docs/assets/nile-animator-icon.gif" width="112" height="112" alt="A grass-green hexagon gently moves while its two white-circle eyes glance and blink.">
  </picture>
</div>

<h1 align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/nile-animator-title-still.svg">
    <img src="docs/assets/nile-animator-title.gif" width="960" alt="nile-animator — custom ribbon lettering with a flowing green highlight.">
  </picture>
</h1>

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
small Blender Python helpers, starter scenes and source notices. Renderers,
models, media and full upstream source trees stay outside the install package.

## Install with npx

After this compact root is committed and published to the repository:

```sh
DO_NOT_TRACK=1 npx skills add KikiProjecto/nile-animator --skill nile-animator --agent codex --yes
```

Remove `--agent codex --yes` for interactive selection. Use the destination
reported by your CLI. For a project installation, verify with:

```sh
python3 -B .agents/skills/nile-animator/scripts/verify_compact.py
```

The Skills CLI can clone the repository before selecting a subdirectory. Moving
the compact package to the root removes the large source library from the
current install tree. A nested skill URL alone does not solve download size.
Existing Git history is preserved; publish the compact root before testing the
remote command. Local checks do not establish remote publication.

## Install with curl

After publishing the root installer and compact release assets:

```sh
curl -fsSL https://raw.githubusercontent.com/KikiProjecto/nile-animator/main/install.sh | sh
```

Requires Python 3.10+ and curl. Downloads at most 16 MiB for the compact archive,
checks the SHA-256 sidecar and file manifest, then installs without overwriting
an existing skill. It never downloads the repository source archive. Publish
`nile-animator-compact.tar.gz` and `nile-animator-compact.tar.gz.sha256` together.

To install a downloaded archive immediately, without GitHub publication:

```sh
sh /path/to/nile-animator/install.sh --archive /path/to/nile-animator-compact.tar.gz \
  --directory /path/to/my-project/.agents/skills
```

For project scope through curl, use `sh -s -- --scope project --project /path/to/project`
on the right side of the pipe. Existing installations are preserved; use a fresh
destination when comparing revisions.

## Use

Ask the CLI agent to read [SKILL.md](SKILL.md). Then load only the selected route:

```sh
python3 -B scripts/reference.py read workflow
python3 -B scripts/reference.py search blender
python3 -B scripts/reference.py read skill:blender-core
python3 -B scripts/doctor.py
```

Supporting Markdown and default Blender scripts are included. Optional upstream
assets, non-Blender runtime helpers and full source examples may still require
the separately preserved full source library. A guide does not activate MCP,
install a renderer, authenticate an account or establish production readiness.

- [Production contract](docs/OPERATING.md)
- [Contents and limits](docs/CONTENTS.md)
- [Blender guidance](docs/BLENDER.md)
- [Rights and notices](docs/DISTRIBUTION.md)
- [Refresh and release](docs/MAINTENANCE.md)

The full local library is preserved separately at
`~/Projects/nile-animator-full-source-20261205/` on the originating workstation.
It is optional for routine skill installation. No repository or release is
published by these files or the installer.
